"""NOCA is driven by its own command line. It pauses before tool calls, not effects (E0008)."""
import json, re
from .. import permissions as perm
from .base import Adapter, Op

class NocaError(Exception):
    pass

class Noca(Adapter):
    """Sends commands (call) and reads back what a followed worker reports (follow, poll, decide).
    The transport runs the argv and returns what noca-agent printed."""
    component = "noca"
    ops = (
        # A run can do anything on screen, so it is held as an access-level effect before it starts.
        Op("run", "outside_write", "noca.commands", "Have a worker do this", ("task_id", "query", "mode")),
        Op("status", "read", "noca.commands", "How is that worker doing", ("task_id",)),
        Op("events", "read", "noca.commands", "Show the worker steps", ("task_id", "after")),
        Op("pause", "write", "noca.commands", "Pause the worker", ("task_id",)),
        Op("stop", "write", "noca.commands", "Stop the worker", ("task_id",)),
        Op("respond", "outside_write", "noca.respond", "Approve the worker step", ("task_id", "request_id", "decision")),
        # NOCA only records an answer. The task stays stopped until resume runs.
        Op("resume", "outside_write", "noca.commands", "Let the worker carry on", ("task_id",)),
        Op("answer", "outside_write", "noca.commands", "Answer the worker question", ("task_id", "request_id", "answer")),
    )

    def __init__(self, transport, gate, ledger):
        super().__init__(transport, gate, ledger)
        self.followed = {}      # task_id -> job, asker, steps already told
        self.open = {}          # gate item id -> task_id, request_id, the request as shown

    def validate(self, op, args):
        for k in ("task_id", "request_id"):
            if k in args and not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", str(args[k])):
                raise perm.Refused("bad %s" % k)
        if op.name == "run" and (args["mode"] not in ("sequential", "parallel") or not args["query"].strip()):
            raise perm.Refused("mode is sequential or parallel, and the query is not empty")
        if op.name == "respond" and args["decision"] not in ("approve", "deny"):
            raise perm.Refused("decision is approve or deny")
        if op.name == "answer" and not args["answer"].strip():
            raise perm.Refused("the answer is not empty")

    def build(self, op, args):
        # --approve-tools is never passed: that would authorize every tool for the run.
        argv = ["noca-agent", "respond" if op.name == "answer" else op.name]
        for k in op.params:
            argv.append("--%s=%s" % (k.replace("_", "-"), args[k]))
        return {"argv": argv}

    def call(self, p, op_name, desktop, args=None, approval=None, **checks):
        if op_name in ("respond", "answer"):
            # No rule, relaxed or not, lets an agent answer a worker that waits for a person.
            if p is not None and p.kind != "person":
                raise perm.Refused("only a person answers a worker")
            if str((args or {}).get("task_id")) in self.followed:
                raise perm.Refused("answer a followed task through its Decide item")
        return super().call(p, op_name, desktop, args, approval=approval, **checks)

    # What the worker reports back.
    def follow(self, task_id, job, asker):
        if asker.id != job.asked_by or asker.kind != "person":
            raise perm.Refused("a job is followed for the person who asked")
        self.followed[task_id] = {"job": job, "asker": asker, "told": set()}

    def _cli(self, op_name, args):
        op = self.by_name[op_name]
        self.validate(op, args)
        try:
            out = json.loads(self.transport(self.build(op, args)))
            if not out["ok"]:
                raise NocaError(out["error"]["code"])
            return out["data"]
        except (ValueError, KeyError, TypeError):
            raise NocaError("unreadable reply to %s" % op_name)

    def _status(self, task_id):
        f = self.followed[task_id]
        perm.check(f["asker"], "read", f["job"].desktop)
        return self._cli("status", {"task_id": task_id})

    def _resume(self, task_id, who):
        try:
            self._cli("resume", {"task_id": task_id})
        except NocaError as e:
            if str(e) != "runner_active":       # a live runner reads the answer itself
                raise
        self.ledger.emit("admin.action", who, self.followed[task_id]["job"].desktop,
                         data={"cat": "noca", "act": "resume", "obj": task_id})

    def _items(self, task_id):
        return {i: o for i, o in self.open.items() if o["task"] == task_id}

    def _done(self, item_id, job, who, outcome):
        self.gate.drop(item_id)
        del self.open[item_id]
        self.ledger.emit("decision.done", who, job.desktop, job=job.id, data={"id": item_id, "outcome": outcome})

    def poll(self, task_id):
        """Turn the worker's state into job events and Decide items. Safe to call again and again."""
        f = self.followed[task_id]
        job, asker, agent = f["job"], f["asker"], f["job"].agents[0]
        state = self._status(task_id)
        if job.state in ("done", "failed", "cancelled", "verifying"):
            return state["status"]
        if job.state == "queued":
            job.start(agent)
        plan = state.get("plan") or {}
        plan = plan.get("steps", []) if isinstance(plan, dict) else plan
        order = [s["id"] for s in plan]
        for s in state["steps"]:
            sid = s["step_id"]
            if job.state == "running" and sid in order and sid not in f["told"]:
                f["told"].add(sid)
                job.step(agent, plan[order.index(sid)]["description"], len(order))
        waiting = {r["id"]: r for r in state["requests"] if r["kind"] == "input" and r["status"] == "pending"}
        for item_id, o in self._items(task_id).items():
            if o["request"] not in waiting:     # replaced by the worker, or answered around AURORA
                self._done(item_id, job, "aurora", "withdrawn")
        shown = {o["request"] for o in self._items(task_id).values()}
        for rid, r in waiting.items():
            if rid in shown:
                continue
            calls = r["payload"].get("approvals") or []
            # Every call is shown in full: one decision covers them all.
            body = "\n".join("%s %s" % (c["tool"], json.dumps(c["args"], sort_keys=True)) for c in calls) \
                or r["payload"]["question"]
            item = self.gate.hold(asker, "noca.respond", {"task_id": task_id, "request_id": rid, "calls": calls},
                                  "outside_write", job.desktop, via="noca")
            self.open[item["id"]] = {"task": task_id, "request": rid, "payload": r["payload"], "body": body}
            if job.state == "running":
                job.hold(agent, "the worker waits for a person", "outside_write")
            self.ledger.emit("decision.needed", agent, job.desktop, job=job.id,
                             data={"id": item["id"], "title": "Approve the worker step" if calls else "Answer the worker",
                                   "body": body, "source": "noca"})
        if state["status"] == "succeeded":
            # NOCA's own verdict is the worker's claim. Only AURORA's checker closes the job.
            if job.state == "running":
                job.submit(agent, (state.get("final") or {}).get("conclusion", ""))
            else:
                job.give_up("aurora")   # finished while AURORA held it: someone answered around the gate
        elif state["status"] == "failed":
            job.give_up(agent)
        elif state["status"] == "stopped":
            job.cancel(asker.id)
        elif state["status"] == "awaiting_input" and not waiting and job.state == "running":
            self._resume(task_id, "aurora")     # an earlier resume did not take
        return state["status"]

    def decide(self, item_id, approver, decision=None, answer=None):
        """A person answers a Decide item: approve or deny the calls, or answer the question."""
        o = self.open.get(item_id)
        if o is None:
            raise perm.Refused("nothing to approve")
        self.gate.may_close(item_id, approver)
        task_id, job = o["task"], self.followed[o["task"]]["job"]
        perm.check(approver, "outside_write", job.desktop)
        if bool(o["payload"].get("approvals")) != (decision is not None) or (decision is None) == (answer is None):
            raise perm.Refused("calls take approve or deny, a question takes an answer")
        now = {r["id"]: r for r in self._status(task_id)["requests"] if r["status"] == "pending"}
        if o["request"] not in now or now[o["request"]]["payload"] != o["payload"]:
            raise perm.Refused("the worker no longer asks this: poll again")
        args = {"task_id": task_id, "request_id": o["request"]}
        if decision is not None:
            self._cli("respond", dict(args, decision=decision))
        else:
            self._cli("answer", dict(args, answer=answer))
        self.ledger.emit("admin.action", approver.id, job.desktop,
                         data={"cat": "noca", "act": "respond", "obj": o["request"]})
        self._done(item_id, job, approver.id,
                   {"approve": "approved", "deny": "denied", None: "answered"}[decision])
        if not self._items(task_id):     # NOCA refuses to resume while another question is open
            if job.state == "held":
                job.release(approver)
            self._resume(task_id, approver.id)
