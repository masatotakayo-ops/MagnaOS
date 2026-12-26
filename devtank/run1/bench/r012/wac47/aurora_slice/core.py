"""Ask -> job -> worker drafts -> Decide holds the send -> AURORA sends -> checker -> Done.

The rule this file keeps: the worker never sends. AURORA sends through its own adapter the exact
bytes the person approved, and Done needs the world to show those bytes, exactly once."""
import itertools, re
from aurora_contracts import events, gate as gates, permissions as perm
from aurora_contracts.adapters.buzz import Buzz
from aurora_contracts.adapters.noca import Noca, NocaBridge
from aurora_contracts.job import Job
from . import mocks

ASK = re.compile(r"^send (?:the )?line (\d+) findings to (.+?)\.?$", re.I)

class DraftBridge(NocaBridge):
    """NOCA's success ends the draft, not the job: the send is still to come."""
    draft = None

    def _verdict(self, state):
        if state["status"] == "succeeded" and self.job.state in ("queued", "running"):
            if self.job.state == "queued":
                self.job.start(self.agent)
            self.draft = state["final"]["conclusion"]
            return
        super()._verdict(state)

class Slice:
    def __init__(self, noca=None, buzz=None, facts=mocks.FINDINGS):
        self.ledger = events.Ledger(*events.hmac_keys())
        self.gate = gates.Gate()
        self.noca_mock, self.buzz_mock = noca or mocks.MockNoca(), buzz or mocks.MockBuzz()
        self.facts = dict(facts)      # the source record the checker reads, not the worker's copy
        self.places = {"plant-leads": perm.Place("plant", "internal")}
        self.noca = Noca(self.noca_mock, self.gate, self.ledger)
        self.jobs, self.decide, self.plan, self.evidence = {}, {}, {}, {}
        self._n = itertools.count(1)

    def agent_for(self, p):
        return perm.Principal("yield-analyst", "Member", kind="agent", owner=p.id, desktops=p.desktops)

    def buzz(self, agent):
        return Buzz(self.buzz_mock.as_signer(agent.id), self.gate, self.ledger, self.places)

    def _emit(self, etype, actor, job, data):
        self.ledger.emit(etype, actor, job.desktop, job=job.id, data=data)

    def _hold(self, item, job_id, title, then):
        """Put a held gate item in Decide. then(approval) runs only after a person says yes."""
        job = self.jobs[job_id]
        self.decide[item["id"]] = {"item": item, "job": job_id, "title": title, "state": job.state, "then": then}
        self._emit("decision.needed", item["requester"], job,
                   {"id": item["id"], "title": title, "source": "gate"})
        return item["id"]

    def _refuse_only(self, item, job):
        """A worker never acts by itself (E0065), whatever it read. Its request is shown in Decide so a
        person can refuse it. The gate item leaves pending, so no approval token can be made from it."""
        self.gate.pending.pop(item["id"], None)
        self.decide[item["id"]] = {"item": item, "job": job.id, "state": job.state, "then": None,
                                   "title": "Refuse only. The worker asked to act by itself: %s" % item["body"]}

    def _stop_worker(self, job):
        p = self.plan[job.id]["asker"]
        if self.noca.call(p, "stop", job.desktop, {"task_id": job.id}).get("ok") is not True:
            raise perm.Refused("NOCA did not stop the worker")

    def deny(self, item_id, approver):
        """Refuse a Decide item. The job ends failed; nothing more from that run is used or resumed."""
        d = self.decide.get(item_id)
        if d is None:
            raise perm.Refused("nothing to refuse")
        job = self.jobs[d["job"]]
        if job.state != d["state"]:
            self._drop(item_id)
            raise perm.Refused("that job is %s now" % job.state)
        item = d["item"]
        if not (perm.may_approve(approver, job.asked_by, item["effect"], job.desktop)
                and all(perm.cleared(approver, c) for c in item["labels"])):
            raise perm.Refused("this person may not decide it")
        if d["then"] is None:
            self._stop_worker(job)               # first: if NOCA does not stop, the item stays
        for i in [i for i, x in self.decide.items() if x["job"] == job.id]:
            self._drop(i)
            self._emit("decision.done", approver.id, job, {"id": i, "outcome": "denied", "by": approver.id})
        job.give_up(approver.id)
        return job

    # Ask
    def ask(self, text, p, desktop="plant"):
        """A closed grammar stands in for the model. Not understood or not allowed means no job."""
        perm.signed_in(p)
        m = ASK.match(" ".join(text.split()))
        if p.kind != "person" or not m:
            raise perm.Refused("I did not understand that request")
        line, channel = int(m[1]), m[2].lower().replace(" ", "-")
        if line != self.facts["line"]:
            raise perm.Refused("there are no findings for line %d" % line)
        perm.enter(p, desktop, self.places.get(channel))
        perm.check(p, "send", desktop, data_class="internal", target_class=self.places[channel].label)
        job = Job("J%d" % next(self._n), p.id, desktop, "line%d" % line, ("yield-analyst",), ("mock",),
                  1.0, 10, ledger=self.ledger)
        self.jobs[job.id] = job
        self.plan[job.id] = {"channel": channel, "asker": p, "agent": self.agent_for(p)}
        bridge = DraftBridge(self.noca, job, p, "yield-analyst")
        args = {"task_id": job.id, "query": text, "mode": "sequential"}
        try:
            self.noca.call(p, "run", desktop, args)
        except gates.Held as h:           # the NOCA adapter holds every run (E0008)
            def start(approval):
                self.noca.call(p, "run", desktop, args, approval=approval)
                job.spend()
                for item in bridge.pull():       # the worker asked to act by itself
                    self._refuse_only(item, job)
                if job.state == "running" and bridge.draft:
                    self._propose(job.id, bridge.draft)
            self._hold(h.item, job.id, "Start the worker: %s" % text, start)
        return job

    # Decide
    def _propose(self, job_id, text):
        job, plan = self.jobs[job_id], self.plan[job_id]
        args = {"channel": plan["channel"], "text": text}
        adapter = self.buzz(plan["agent"])
        try:
            adapter.call(plan["agent"], "post", job.desktop, args, data_class="internal")
        except gates.Held as h:
            item, approved = h.item, h.item["digest"]      # h itself is gone after this block
            job.hold(job.agents[0], "Send to %s" % args["channel"], kind=item["effect"])

            def send(approval):
                try:
                    before = {e["id"] for e in adapter.call(plan["agent"], "read_group", job.desktop,
                                                            {"channel": args["channel"]})}
                    adapter.call(plan["agent"], "post", job.desktop, args, approval=approval,
                                 data_class="internal")
                except ConnectionError:
                    self._propose(job_id, text)      # hold again, with a new Decide item
                    raise
                job.submit(job.agents[0], text)
                self.verify(job_id, approved, before)
            self._hold(item, job_id, "Send to %s: %s" % (args["channel"], text), send)
            return
        raise perm.Refused("the gate did not hold a send")

    def approve(self, item_id, approver):
        d = self.decide.get(item_id)
        if d is None:
            raise perm.Refused("nothing to approve")
        job = self.jobs[d["job"]]
        # Job.cancel leaves the gate item in place, so the job is checked before a token is minted.
        if job.state != d["state"]:
            self._drop(item_id)
            raise perm.Refused("that job is %s now" % job.state)
        if d["then"] is None:
            perm.signed_in(approver)
            self.ledger.emit("admin.action", approver.id, job.desktop, job=job.id,
                             data={"cat": "noca", "act": "approve.refused", "obj": item_id})
            raise perm.Refused("a worker never acts by itself; this request can only be refused")
        token = self.gate.approve(item_id, approver)      # authority and clearance: the gate's rules
        del self.decide[item_id]
        self._emit("decision.done", approver.id, job, {"id": item_id, "outcome": "approved", "by": approver.id})
        if job.state == "held":
            job.release(approver)
        d["then"](token)
        return job

    def _drop(self, item_id):
        self.decide.pop(item_id, None)
        self.gate.pending.pop(item_id, None)

    def cancel(self, job_id, p):
        job = self.jobs[job_id]
        if not perm.may_approve(p, job.asked_by, "send", job.desktop):
            raise perm.Refused("this person may not cancel it")
        if any(d["job"] == job_id and d["then"] is None for d in self.decide.values()):
            self._stop_worker(job)
        job.cancel(p.id)
        for i in [i for i, d in self.decide.items() if d["job"] == job_id]:
            self._drop(i)

    # Checker
    def verify(self, job_id, approved_digest, before):
        """Read the group back. Pass only if one new message of this agent is exactly what was approved
        and says what the source record says."""
        job, plan = self.jobs[job_id], self.plan[job_id]
        checker = perm.Principal("checker", "Member", kind="agent", owner=job.asked_by,
                                 desktops=frozenset({job.desktop}))
        seen = self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": plan["channel"]})
        new = [e for e in seen if e["id"] not in before and e["pubkey"] == plan["agent"].id]
        same = [e for e in new if gates.digest("buzz.post", {"channel": plan["channel"], "text": e["content"]})
                == approved_digest]
        f = self.facts
        said = bool(new) and all(
            re.search(r"(?<![\w.])%s(?!\w|\.\d)" % re.escape(str(v)), new[0]["content"])
            for v in ("Line %s" % f["line"], f["cause"], f["yield_drop"]))
        ok = len(new) == 1 and len(same) == 1 and said
        found = ["%d new message(s) in %s" % (len(new), plan["channel"]),
                 "approved digest %s, matching message(s) %d" % (approved_digest[:12], len(same)),
                 "source facts present: %s" % said]
        self.evidence[job_id] = found
        job.check("checker", ok, found, verified_steps=range(len(job.steps)) if ok else ())
        return ok
