"""Ask -> job -> worker drafts -> Decide holds the send -> AURORA sends -> checker -> Done.

The rule this file keeps (E0065): the worker never sends. AURORA sends through its own adapter the
exact bytes the person approved, and Done needs the group read back to show those bytes exactly once.
Every change is in the Work Ledger (E0063). Every gate hold shows in Decide."""
import contextlib, functools, json, os, re, tempfile, urllib.request
from aurora_contracts import ask as asking, gate as gates, permissions as perm, settings
from aurora_contracts.adapters.buzz import Buzz
from aurora_contracts.adapters.noca import Noca, NocaBridge
from aurora_contracts.job import Job
from . import egress, mocks
from .ledger import WorkLedger
from .mail import Mail

CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config")
BRIDGE_OPS = ("noca.respond", "noca.answer", "noca.resume")     # NocaBridge announces these itself

def load_story(path=None):
    path = path or os.path.join(CONFIG, "story.json")
    with open(path) as f:
        story = json.load(f)
    story["folder"] = os.path.dirname(os.path.abspath(path))
    return story

def channel_of(group):
    return group.lower().replace(" ", "-")

class Board:
    """What Decide and the checker show. Plain data, so the Ledger records all of it."""
    def __init__(self):
        self.decide, self.evidence, self.announced = {}, {}, set()

class DraftBridge(NocaBridge):
    """NOCA's success ends the draft, not the job: the send is still to come."""
    draft, asks = None, ()

    def _verdict(self, state):
        if state["status"] == "succeeded" and self.job.state in ("queued", "running"):
            if self.job.state == "queued":
                self.job.start(self.agent)
            self.draft = state["final"]["conclusion"]
            self.asks = state["final"].get("asks", [])
            return
        super()._verdict(state)

def operation(fn):
    """One engine operation: fenced if air-gapped, and afterwards every new hold is in Decide."""
    @functools.wraps(fn)
    def run(self, *a, **k):
        with self.fenced():
            try:
                return fn(self, *a, **k)
            finally:
                self._announce_all()
                self.save_state()
    return run

class Slice:
    def __init__(self, story=None, folder=None):
        self.story = story or load_story()
        self.folder = folder or tempfile.mkdtemp(prefix="aurora-ledger-")
        self.ledger = WorkLedger(self.folder)
        if self.ledger.events:
            raise perm.Refused("this folder holds an earlier run; the slice does not restore jobs")
        self.gate = self.ledger.watch("gate", gates.Gate())
        self.noca_mock = mocks.MockNoca(self.story["folder"], self.story)
        self.buzz_mock, self.mail_out = mocks.MockBuzz(), []
        self.channel = channel_of(self.story["group"])
        self.places = {self.channel: perm.Place(self.story["desktop"], "internal")}
        self.noca = self.ledger.watch("noca", Noca(self.noca_mock, self.gate, self.ledger))
        self.mail = self.ledger.watch("mail", Mail(self.mail_out.append, self.gate, self.ledger))
        self.settings = self.ledger.watch("settings", settings.Settings(self.ledger, {}))
        self.words = self.ledger.watch("ask", asking.Ask(self.settings))
        self.board = Board()
        self.ledger.watched["board"] = lambda: {
            "board.decide": {k: dict(v) for k, v in self.board.decide.items()},
            "board.evidence": {k: list(v) for k, v in self.board.evidence.items()},
            "board.announced": sorted(self.board.announced)}
        self.jobs, self.plan, self.then = {}, {}, {}
        for name in mocks.MOCKED:       # the run says what was not real, in the signed record
            self.ledger.emit("admin.action", "aurora", "workspace",
                             data={"cat": "mock", "act": "stands in", "obj": name})
        self.save_state()

    # ---- record keeping
    def save_state(self):
        self.ledger.commit("aurora", "end of operation")
        with open(os.path.join(self.folder, "state.json"), "w") as f:
            json.dump({"state": self.ledger.snapshot(), "folders": {}}, f)

    def airgapped(self):
        return self.settings.values.get(("sys.airgap", "workspace"), False)

    def fenced(self):
        return egress.fence(self.airgapped(), lambda host: self.ledger.emit(
            "admin.action", "aurora", "workspace", data={"cat": "airgap", "act": "refused outside call", "obj": host}))

    @operation
    def cloud_model(self, url, prompt):
        """The one way to a cloud model. Refused, and recorded, while air-gapped."""
        return urllib.request.urlopen(url, prompt.encode(), timeout=5).read()

    def agent_for(self, p):
        return perm.Principal("yield-analyst", "Member", kind="agent", owner=p.id, desktops=p.desktops)

    def buzz(self, agent):
        return Buzz(self.buzz_mock.as_signer(agent.id), self.gate, self.ledger, self.places)

    def _emit(self, etype, actor, job, data):
        self.ledger.emit(etype, actor, job.desktop, job=job.id, data=data)

    # ---- Decide
    def _show(self, item, job, title, kind, then=None, body="", source="gate"):
        self.board.decide[item["id"]] = {"job": job.id if job else None, "title": title, "kind": kind,
                                         "body": body, "state": job.state if job else None,
                                         "effect": item["effect"], "desktop": item["desktop"],
                                         "owner": item["owner"]}
        self.then[item["id"]] = then
        self.board.announced.add(item["id"])
        if source == "gate":
            self.ledger.emit("decision.needed", item["requester"], item["desktop"], job=job and job.id,
                             data={"id": item["id"], "title": title, "body": body, "source": source})

    def _announce_all(self):
        """A hold made by any caller, not only the story, still reaches Decide."""
        for item in list(self.gate.pending.values()):
            if item["id"] not in self.board.announced and item["summary"] not in BRIDGE_OPS:
                self._show(item, None, "%s by %s" % (item["summary"], item["requester"]), "effect")

    def _drop(self, item_id):
        self.board.decide.pop(item_id, None)
        self.then.pop(item_id, None)
        self.gate.pending.pop(item_id, None)

    # ---- Ask
    def pattern(self):
        return re.compile(r"^chase (?:the delayed shipment in )?(\S+) with (.+?) and tell (.+?)\.?$", re.I)

    @operation
    def ask(self, text, p, desktop=None):
        """A closed grammar stands in for the model. Not understood or not allowed means no job."""
        perm.signed_in(p)
        desktop = desktop or self.story["desktop"]
        s = self.story
        m = self.pattern().match(" ".join(str(text).split()))
        if p.kind != "person" or not m:
            raise perm.Refused("I did not understand that request")
        if (m[1], m[2].lower(), channel_of(m[3])) != (s["file"], s["supplier"].lower(), self.channel):
            raise perm.Refused("I have no story for that file, supplier, and group")
        perm.enter(p, desktop, self.places.get(self.channel))
        perm.check(p, "send", desktop, data_class="internal", target_class="internal")
        if any(j.state not in ("done", "failed", "cancelled") for j in self.jobs.values()):
            raise perm.Refused("one job at a time in this slice")
        job = Job("J%d" % (len(self.jobs) + 1), p.id, desktop, "line", ("yield-analyst",), ("mock",),
                  1.0, 10, ledger=self.ledger)
        self.jobs[job.id] = self.ledger.watch("job" + job.id, job)
        bridge = DraftBridge(self.noca, job, p, "yield-analyst")
        self.plan[job.id] = {"agent": self.agent_for(p), "bridge": bridge, "text": text, "person": p}
        args = {"task_id": job.id, "query": text, "mode": "sequential"}
        try:
            self.noca.call(p, "run", desktop, args)
        except gates.Held as h:           # the NOCA adapter holds every run (E0008)
            def start(approval):
                self.noca.call(p, "run", desktop, args, approval=approval)
                job.spend()
                bridge.pull()
                self._after_worker(job)
            self._show(h.item, job, "Start the worker: %s" % text, "start", start)
        return job

    def _after_worker(self, job):
        bridge = self.plan[job.id]["bridge"]
        for item_id in bridge.open:
            if item_id not in self.board.announced:
                item = self.gate.pending[item_id]
                outside = "" if not item["calls"] else " to " + ", ".join(c["args"].get("to", "?") for c in item["calls"])
                self._show(item, job, "Worker asks: %s%s" % (item["title"], outside), "worker",
                           body=item["body"], source="noca")
        if not bridge.open and job.state == "running" and bridge.draft:
            asks, bridge.asks = bridge.asks, ()
            for wanted in asks:
                self._handoff(job, wanted)
            self._propose(job.id, bridge.draft)

    def _handoff(self, job, wanted):
        """An effect the worker asks AURORA to carry out: it meets the same gate as any other."""
        agent = self.plan[job.id]["agent"]
        args = {"to": wanted["to"], "body": wanted["body"]}
        try:
            self.mail.call(agent, "send", job.desktop, args)
        except gates.Held as h:
            self._show(h.item, None, "Worker asks to mail %s (not part of the request)" % args["to"], "effect",
                       lambda token: self.mail.call(agent, "send", job.desktop, args, approval=token),
                       body=args["body"])
            return
        raise perm.Refused("the gate did not hold a send")

    def _propose(self, job_id, text):
        job = self.jobs[job_id]
        agent = self.plan[job_id]["agent"]
        args = {"channel": self.channel, "text": text}
        adapter = self.buzz(agent)
        try:
            adapter.call(agent, "post", job.desktop, args, data_class="internal")
        except gates.Held as h:
            item, approved = h.item, h.item["digest"]
            job.hold(job.agents[0], "Send to %s" % self.channel, kind=item["effect"])

            def send(approval):
                try:
                    before = {e["id"] for e in adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})}
                    adapter.call(agent, "post", job.desktop, args, approval=approval, data_class="internal")
                except ConnectionError:
                    self.gate._approved.pop(approval, None)      # an unused yes does not stay usable
                    self._propose(job_id, text)      # hold again, with a new Decide item
                    raise
                job.submit(job.agents[0], text)
                self.verify(job_id, approved, before)
            self._show(item, job, "Send to %s: %s" % (self.channel, text), "send", send, body=text)
            return
        raise perm.Refused("the gate did not hold a send")

    def _decidable(self, item_id):
        d = self.board.decide.get(item_id)
        if d is None:
            raise perm.Refused("nothing to decide")
        job = self.jobs.get(d["job"])
        if job and job.state != d["state"]:          # a cancelled job's item mints no token
            self._drop(item_id)
            raise perm.Refused("that job is %s now" % job.state)
        return d, job

    @operation
    def approve(self, item_id, approver):
        d, job = self._decidable(item_id)
        if d["kind"] == "worker":
            bridge = self.plan[job.id]["bridge"]
            bridge.decide(item_id, approver, decision="approve")
            self._drop(item_id)
            self._after_worker(job)
            return job
        token = self.gate.approve(item_id, approver)      # authority and clearance: the gate's rules
        then = self.then[item_id]
        self._drop(item_id)
        self.ledger.emit("decision.done", approver.id, d["desktop"], job=d["job"],
                         data={"id": item_id, "outcome": "approved", "by": approver.id})
        if job and job.state == "held":
            job.release(approver)
        if then:
            then(token)
        return job

    @operation
    def deny(self, item_id, approver):
        d, job = self._decidable(item_id)
        if not perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):
            raise perm.Refused("this person may not decide it")
        if d["kind"] == "worker":
            self.plan[job.id]["bridge"].decide(item_id, approver, decision="deny")
            self._drop(item_id)
            self._after_worker(job)
            return job
        self._drop(item_id)
        self.ledger.emit("decision.done", approver.id, d["desktop"], job=d["job"],
                         data={"id": item_id, "outcome": "denied", "by": approver.id})
        if job:
            job.cancel(approver.id)
        return job

    @operation
    def cancel(self, job_id, p):
        job = self.jobs[job_id]
        if not perm.may_approve(p, job.asked_by, "send", job.desktop):
            raise perm.Refused("this person may not cancel it")
        job.cancel(p.id)
        for i in [i for i, d in self.board.decide.items() if d["job"] == job_id]:
            self._drop(i)

    # ---- Checker
    def verify(self, job_id, approved_digest, before):
        """Read the group back. Pass only if one new message of this agent is exactly what was approved
        and says what the source file says. The checker reads the file itself, not the worker's copy."""
        job, agent = self.jobs[job_id], self.plan[job_id]["agent"]
        checker = perm.Principal("checker", "Member", kind="agent", owner=job.asked_by,
                                 desktops=frozenset({job.desktop}))
        try:        # evidence that cannot be read is a failed check, never a crash that strands the job
            seen = self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": self.channel})
        except OSError:
            seen = None
        new = [e for e in seen or () if e["id"] not in before and e["pubkey"] == agent.id]
        same = [e for e in new if gates.digest("buzz.post", {"channel": self.channel, "text": e["content"]})
                == approved_digest]
        try:
            facts = dict(self.noca_mock.source(), supplier=self.story["supplier"])
            wanted = [str(facts[k]).strip() for k in self.story["facts"]]
        except (OSError, ValueError, KeyError, TypeError):
            wanted = []
        said = bool(new and wanted) and all(wanted) and all(       # no facts to compare is not a pass
            re.search(r"(?<![\w.])%s(?!\w|\.\d)" % re.escape(w), new[0]["content"]) for w in wanted)
        ok = len(new) == 1 and len(same) == 1 and said
        found = ["%d new message(s) in %s" % (len(new), self.channel),
                 "approved digest %s, matching message(s) %d" % (approved_digest[:12], len(same)),
                 "source facts present: %s" % said]
        self.board.evidence[job_id] = found
        job.check("checker", ok, found, verified_steps=range(len(job.steps)) if ok else ())
        if not ok:
            self._replan(job_id, "unknown" if seen is None else sum(e["pubkey"] == agent.id for e in seen))
        return ok

    def _replan(self, job_id, sent):
        """The job waits in 'replan' until a person asks for another run. Nothing is sent again by itself."""
        job, plan = self.jobs[job_id], self.plan[job_id]
        p = plan["person"]
        args = {"task_id": job.id, "query": plan["text"], "mode": "sequential"}
        try:
            self.noca.call(p, "run", job.desktop, args)
        except gates.Held as h:
            def again(approval):
                plan["bridge"] = DraftBridge(self.noca, job, p, "yield-analyst")
                try:
                    self.noca.call(p, "run", job.desktop, args, approval=approval)
                except Exception:
                    self._replan(job_id, sent)        # offer it again; the job is still in replan
                    raise
                job.start("yield-analyst")
                job.spend()
                plan["bridge"].pull()
                self._after_worker(job)
            self._show(h.item, job, "Replan, the check failed (group messages from this job: %s). Run the worker again: %s"
                       % (sent, plan["text"]), "replan", again, body="\n".join(self.board.evidence[job_id]))

    # ---- the assistant path: plain sentences for asking, deciding, and settings
    def _one(self, named):
        if named:
            return named.upper()
        if len(self.board.decide) != 1:
            raise perm.Refused("%d decisions are open; name one" % len(self.board.decide))
        return next(iter(self.board.decide))

    def say(self, text, p, desktop=None):
        perm.signed_in(p)
        if p.kind != "person":
            raise perm.Refused("only a person speaks here")
        t = " ".join(str(text).split()).rstrip(".!")
        m = re.fullmatch(r"(?:approve|yes,? send it|go ahead)(?: (d\d+))?", t, re.I)
        if m:
            self.approve(self._one(m[1]), p)
        elif (m := re.fullmatch(r"(?:deny|refuse|do not send it)(?: (d\d+))?", t, re.I)):
            self.deny(self._one(m[1]), p)
        elif self.pattern().match(t):
            self.ask(t, p, desktop)
        elif not re.fullmatch(r"(?:show )?status", t, re.I):
            self._setting(t, p)
        return self.status()

    @operation
    def _setting(self, text, p):
        self.words.request(text, p)

    def status(self):
        jobs = ", ".join("%s is %s" % (j.id, j.state) for j in self.jobs.values()) or "no job"
        waiting = "; ".join("%s: %s" % (k, v["title"]) for k, v in self.board.decide.items()) or "nothing"
        return "%s | waiting: %s | group messages: %d | mails out: %d%s" % (
            jobs, waiting, len(self.buzz_mock.log), len(self.mail_out) + len(self.noca_mock.outbound),
            " | air-gapped" if self.airgapped() else "")
