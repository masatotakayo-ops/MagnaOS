"""NOCA is driven by its own command line. It pauses before tool calls, not effects (E0008).
NocaBridge reads back what a worker reports: steps, approval requests, and the final verdict."""
import json, re
from .. import permissions as perm
from ..gate import Held
from .base import Adapter, Op

class Noca(Adapter):
    component = "noca"
    ops = (
        # A run can do anything on screen, so it is held as an access-level effect before it starts.
        Op("run", "outside_write", "noca.commands", "Have a worker do this", ("task_id", "query", "mode")),
        Op("status", "read", "noca.commands", "How is that worker doing", ("task_id",)),
        Op("events", "read", "noca.commands", "Show the worker steps", ("task_id", "after")),
        Op("pause", "write", "noca.commands", "Pause the worker", ("task_id",)),
        Op("stop", "write", "noca.commands", "Stop the worker", ("task_id",)),
        Op("respond", "outside_write", "noca.respond", "Approve the worker step", ("task_id", "request_id", "decision")),
        Op("answer", "outside_write", "noca.commands", "Answer the worker question", ("task_id", "request_id", "answer")),
        # respond only records the answer; the worker stays stopped until it is resumed.
        Op("resume", "outside_write", "noca.commands", "Let the worker continue", ("task_id",)),
    )

    def validate(self, op, args):
        for k in ("task_id", "request_id"):
            if k in args and not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", str(args[k])):
                raise perm.Refused("bad %s" % k)
        if op.name == "run" and (args["mode"] not in ("sequential", "parallel") or not args["query"].strip()):
            raise perm.Refused("mode is sequential or parallel, and the query is not empty")
        if op.name == "respond" and args["decision"] not in ("approve", "deny"):
            raise perm.Refused("decision is approve or deny")
        if op.name == "answer" and not args["answer"].strip():
            raise perm.Refused("the answer is empty")

    def build(self, op, args):
        # --approve-tools is never passed: that would authorize every tool for the run.
        # NOCA has no answer command: an answer goes through respond.
        argv = ["noca-agent", "respond" if op.name == "answer" else op.name]
        for k in op.params:
            argv.append("--%s=%s" % (k.replace("_", "-"), args[k]))
        return {"argv": argv}


class NocaBridge:
    """One AURORA job to one NOCA task (task_id is the job id). The transport returns NOCA's
    JSON envelope. Call pull() to read; call decide() when a person answers a Decide item."""
    def __init__(self, adapter, job, requester, agent, cursor=0):
        self.adapter, self.job, self.who, self.agent = adapter, job, requester, agent
        self.cursor = cursor
        self.open = {}          # Decide item id -> NOCA request id
        self.seen_requests, self.seen_steps, self.plan = set(), [], {}

    def _call(self, op, approval=None, **args):
        args = dict(args, task_id=self.job.id)
        out = self.adapter.call(self.who, op, self.job.desktop, args, approval=approval)
        if not isinstance(out, dict) or out.get("ok") is not True:
            raise perm.Refused("NOCA refused %s: %s" % (op, (out or {}).get("error")))
        return out["data"]

    def _emit(self, etype, actor, data):
        self.adapter.ledger.emit(etype, actor, self.job.desktop, job=self.job.id, data=data)

    def _approved(self, op, approver, **args):
        """Run a held operation on this person's authority, through the one gate."""
        try:
            return self._call(op, **args)
        except Held as h:
            gate = self.adapter.gate
            try:
                return self._call(op, approval=gate.approve(h.item["id"], approver), **args)
            finally:
                gate.pending.pop(h.item["id"], None)

    def pull(self):
        """Turn what is new into job moves, events, and Decide items. Returns the new items."""
        fresh = []
        while True:
            batch = self._call("events", after=self.cursor)["events"]
            fresh += batch
            if batch:
                self.cursor = batch[-1]["seq"]
            if len(batch) < 100:        # NOCA's page size
                break
        state = self._call("status")
        job = self.job
        for e in fresh:
            if e["kind"] != "progress":
                continue
            self.plan = e["data"].get("plan") or self.plan
            for sid in e["data"].get("started_steps", []):
                if sid in self.seen_steps:
                    continue
                self.seen_steps.append(sid)
                if job.state == "queued":
                    job.start(self.agent)
                steps = self.plan.get("steps", [])
                label = next((s.get("description") for s in steps if s["id"] == sid), None)
                if job.state == "running":
                    job.step(self.agent, label or sid, max(len(steps), len(job.steps) + 1))
        requests = {r["id"]: r for r in state["requests"] if r["kind"] == "input"}
        for item_id, rid in list(self.open.items()):
            if requests.get(rid, {}).get("status") != "pending":
                # Answered at the NOCA command line, not through AURORA: record it, never hide it.
                del self.open[item_id]
                self.adapter.gate.pending.pop(item_id, None)
                self._emit("decision.done", "noca", {"id": item_id, "outcome": "answered outside AURORA"})
        new = [self._raise(r) for rid, r in requests.items()
               if r["status"] == "pending" and rid not in self.seen_requests]
        self._verdict(state)
        return new

    def _raise(self, request):
        rid, payload = request["id"], request["payload"]
        calls = payload.get("approvals") or []
        args = {"task_id": self.job.id, "request_id": rid}
        args.update({"decision": "approve"} if calls else {"answer": "(your answer)"})
        try:
            self.adapter.call(self.who, "respond" if calls else "answer", self.job.desktop, args)
            raise perm.Refused("the gate did not hold a worker request")
        except Held as h:
            item = h.item
        body = "\n".join("%s %s" % (c["tool"], json.dumps(c["args"], sort_keys=True)) for c in calls)
        item.update(request_id=rid, calls=calls, title=payload["question"], body=body)
        if self.job.state == "queued":
            self.job.start(self.agent)
        if self.job.state == "running":
            self.job.hold(self.agent, payload["question"], kind=item["effect"])
        elif self.job.state == "held" and self.job.held_effect == "pause":
            self.job.held_effect = item["effect"]      # now a person must decide
        self.seen_requests.add(rid)
        self.open[item["id"]] = rid
        self._emit("decision.needed", self.agent,
                   {"id": item["id"], "title": item["title"], "body": body, "source": "noca"})
        return item

    def decide(self, item_id, approver, decision=None, answer=None):
        """approve or deny a tool request, or answer a question. The last one resumes the worker."""
        item = self.adapter.gate.pending.get(item_id)
        if item_id not in self.open or item is None:
            raise perm.Refused("nothing to decide")
        # Who may decide is the gate's rule: gate.approve refuses everyone else before NOCA is told.
        if item["calls"]:
            if decision not in ("approve", "deny") or answer is not None:
                raise perm.Refused("approve or deny")
            self._approved("respond", approver, request_id=item["request_id"], decision=decision)
            outcome = {"approve": "approved", "deny": "denied"}[decision]
        else:
            if decision is not None or not str(answer or "").strip():
                raise perm.Refused("this item needs an answer")
            self._approved("answer", approver, request_id=item["request_id"], answer=answer)
            outcome = "answered"
        del self.open[item_id]
        self.adapter.gate.pending.pop(item_id, None)
        self._emit("decision.done", approver.id, {"id": item_id, "outcome": outcome, "by": approver.id})
        if self.open:
            return              # NOCA refuses to resume while a request is unanswered
        if self.job.state == "held":
            self.job.release(approver)
        try:
            self._approved("resume", approver)
        except perm.Refused:
            if self.job.state == "running":
                self.job.hold(self.agent, "the worker did not resume", kind=item["effect"])
            raise
        return self.pull()

    def resume(self, approver):
        """A person continues a paused or interrupted worker."""
        if self.job.state != "held" or self.job.held_effect != "pause" or self.open:
            raise perm.Refused("that worker is not paused")
        self._approved("resume", approver)
        return self.pull()

    def _verdict(self, state):
        """NOCA's own success is a claim: the job waits for a checker, it is never closed here."""
        status, job = state["status"], self.job
        if job.state not in ("queued", "running", "held"):
            return
        if status in ("paused", "interrupted") and not self.open:
            if job.state == "queued":
                job.start(self.agent)
            if job.state == "running":
                job.suspend(self.agent, "the worker is %s" % status)
            return
        if job.state == "held" and job.held_effect == "pause" and status in ("planning", "running", "pausing", "succeeded"):
            job.unsuspend(self.agent)
        if status == "stopped":
            job.cancel(self.who.id)
        elif status == "failed":
            job.give_up(self.agent)
        elif status == "succeeded":
            if job.state == "queued":
                job.start(self.agent)
            if job.state == "held":
                raise perm.Refused("NOCA finished while AURORA holds the job")
            job.submit(self.agent, (state.get("final") or {}).get("conclusion", ""))
