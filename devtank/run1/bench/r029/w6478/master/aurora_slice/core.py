"""Ask -> job -> worker drafts -> Decide holds the send -> AURORA sends -> checker -> Done.

The rule this file keeps (E0065): the worker never sends. AURORA sends through its own adapter the
exact bytes the person approved, and Done needs the group read back to show those bytes exactly once.
Every change is in the Work Ledger (E0063). Every gate hold shows in Decide."""
import contextlib, dataclasses, functools, hashlib, json, os, re, tempfile, urllib.request
from aurora_contracts import ask as asking, gate as gates, permissions as perm, settings
from aurora_contracts.adapters.buzz import Buzz
from aurora_contracts.adapters.noca import NocaBridge
from aurora_contracts.job import BadMove, Job
from . import egress, hands, mocks, restore, worker_answer, workers
from .desk import Desk, MockHands
from .ledger import STATE, WorkLedger, encode, replay
from . import mail
from .mail import Mail

CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config")
ENDED = ("done", "failed", "cancelled")
BRIDGE_OPS = ("noca.respond", "noca.answer", "noca.resume")     # NocaBridge announces these itself

def load_story(path=None):
    path = path or os.path.join(CONFIG, "story.json")
    with open(path) as f:
        story = json.load(f)
    story["folder"] = os.path.dirname(os.path.abspath(path))
    return story

def channel_of(group):
    return group.lower().replace(" ", "-")

def plain(value):
    """What an approval covers, as lines a person can read. Every value is kept; only the JSON marks go."""
    if isinstance(value, dict):
        return "\n".join("%s: %s" % (str(k).replace("_", " "), plain(v).replace("\n", "; ")) for k, v in sorted(value.items()))
    if isinstance(value, (list, tuple)):
        return ", ".join("(%s)" % plain(v).replace("\n", "; ") if isinstance(v, (dict, list, tuple)) else plain(v) for v in value)
    return "none" if value is None else str(value)


class Board:
    """What Decide and the checker show. Plain data, so the Ledger records all of it."""
    def __init__(self):
        self.decide, self.evidence, self.announced = {}, {}, set()

class DraftBridge(NocaBridge):
    """NOCA's success ends the draft, not the job: the send is still to come."""
    draft, asks = None, ()

    def _raise(self, request):
        """The worker may have read hostile text, so AURORA words the title, not the worker (E0068)."""
        calls = request["payload"].get("approvals") or []
        if calls:
            title = "The worker wants to use: %s" % ", ".join(c["tool"] for c in calls)
            request = dict(request, payload=dict(request["payload"], question=title))
        return super()._raise(request)

    def _verdict(self, state):
        if state["status"] == "succeeded" and self.job.state in ("queued", "running"):
            if self.job.state == "queued":
                self.job.start(self.agent)
            self.draft = state["final"]["conclusion"]
            self.asks = state["final"].get("asks", [])
            return
        super()._verdict(state)

def refusals_recorded(act):
    """A try to approve or deny that is refused becomes one signed policy.block entry. A refusal that
    already has its entry (budget, worker rule), or comes after the answer was taken, gets no second one."""
    def wrap(fn):
        @functools.wraps(fn)
        def run(self, item_id, approver):
            seen = len(self.ledger.events)
            try:
                return fn(self, item_id, approver)
            except (perm.Refused, BadMove) as why:
                told = any(e["type"] in ("policy.block", "decision.done")
                           or e["type"] == "admin.action" and e["data"].get("act") == "approve.refused"
                           for e in self.ledger.events[seen:])
                if not told:
                    self.refused_try(act, item_id, approver, why)
                raise
        return run
    return wrap

def operation(fn):
    """One engine operation: fenced if air-gapped, and afterwards every new hold is in Decide."""
    @functools.wraps(fn)
    def run(self, *a, **k):
        with self.fenced():
            try:
                return fn(self, *a, **k)
            finally:
                self._drop_dead()
                self._announce_all()
                self.save_state()
    return run

class Slice:
    def __init__(self, story=None, folder=None, holder=None):
        """holder: the workspace's Settings, shared by every desktop; None for a slice on its own."""
        self.story = story or load_story()
        self.folder = folder or tempfile.mkdtemp(prefix="aurora-ledger-")
        self.ledger = WorkLedger(self.folder)
        saved = json.loads(json.dumps(replay(self.ledger.events)))   # a copy: objects change it
        mark = hashlib.sha256(json.dumps({k: v for k, v in self.story.items() if k != "folder"},
                                         sort_keys=True).encode()).hexdigest()
        # a start-up cut short has no story mark and no job yet: it is simply started again
        fresh = "slice.story" not in saved and not any(e["type"] == "job.created" for e in self.ledger.events)
        if not fresh and saved.get("slice.story") != mark:
            raise perm.Refused("this folder holds a run of another story")
        self.ledger.record = fresh       # no writes while state is being put back
        self.gate = self.ledger.watch("gate", gates.Gate())
        self.worker = workers.Port(self.story["folder"], self.story)
        self.buzz_mock, self.mail_out = mocks.MockBuzz(), []
        world = os.path.join(self.folder, "world")
        self.hands_mock = MockHands(os.path.join(world, "project"))
        self.worker.keep(world)
        self.buzz_mock.keep(world)
        self.worker.bind(self._hands)
        self.channel = channel_of(self.story["group"])
        self.places = {self.channel: perm.Place(self.story["desktop"], "internal")}
        self.noca = self.ledger.watch("noca", worker_answer.PolicedNoca(self.worker, self.gate, self.ledger,
                                                                    self._worker_rule))
        self.mail = self.ledger.watch("mail", Mail(mail.outlet(self.mail_out), self.gate, self.ledger))
        self.desk = self.ledger.watch("desk", Desk(self.hands_mock, self.gate, self.ledger))
        self.desk.project = self.hands_mock.project
        self.shared_settings = holder is not None        # the holder records them, this desktop does not
        self.settings = holder or self.ledger.watch("settings", settings.Settings(self.ledger, {}))
        self.words = self.ledger.watch("ask", asking.Ask(self.settings))
        self.board = Board()
        self.ledger.watched["board"] = lambda: {
            "board.decide": {k: dict(v) for k, v in self.board.decide.items()},
            "board.evidence": {k: list(v) for k, v in self.board.evidence.items()},
            "board.announced": sorted(self.board.announced)}
        self.jobs, self.plan, self.then, self.doing, self.bridges = {}, {}, {}, {}, {}
        self.caps = {}       # desktop -> budget a person set, over the story's
        self.ledger.watched["slice"] = lambda: self._slice_state(mark)
        named = {e["data"].get("obj") for e in self.ledger.events if e["type"] == "admin.action"}
        if not fresh:
            self._restore(saved)
        for name in (self.worker.label(mocks.MOCKED[0]), *mocks.MOCKED[1:]):    # said in the signed record
            if name not in named:
                self.ledger.emit("admin.action", "aurora", "workspace",
                                 data={"cat": "mock", "act": "stands in", "obj": name})
        self.save_state()

    # ---- what the Ledger keeps so that a new process can go on
    def _slice_state(self, mark):
        for jid, b in self.bridges.items():
            self.plan[jid].update(cursor=b.cursor, open=dict(b.open), seen=sorted(b.seen_requests),
                                  steps=list(b.seen_steps), steps_plan=b.plan, draft=b.draft, asks=list(b.asks))
        out = {"slice.story": mark}
        for name in ("plan", "then", "doing", "caps"):
            for k, v in getattr(self, name).items():
                out["slice.%s[%s]" % (name, k)] = json.loads(json.dumps(encode(v)))
        return out

    def _bridge(self, jid):
        plan = self.plan[jid]
        b = DraftBridge(self.noca, self.jobs[jid], restore.who(plan["asker"]), "yield-analyst", plan.get("cursor", 0))
        b.open, b.seen_requests = dict(plan.get("open", {})), set(plan.get("seen", []))
        b.seen_steps = list(plan.get("steps", []))[:len(self.jobs[jid].steps)]
        b.plan, b.draft, b.asks = plan.get("steps_plan", {}), plan.get("draft"), list(plan.get("asks", []))
        self.bridges[jid] = b
        return b

    def _restore(self, saved):
        restore.load(self, saved)
        known = {(e["type"], e["job"]) for e in self.ledger.events}
        for jid, plan in self.plan.items():
            if "job%s.state" % jid in saved:
                job = restore.job(saved, jid, self.ledger)
            else:                       # killed while the job was being made
                job = self._new_job(jid, plan, quiet=("job.created", jid) in known)
            self.jobs[jid] = job
        self.ledger.record = True
        for jid in self.jobs:
            self.ledger.watch("job" + jid, self.jobs[jid])
            if self.plan[jid].get("kind") != "answer":          # an answer job has no worker
                self._bridge(jid)
        self.ledger.emit("admin.action", "aurora", "workspace", data={"cat": "slice", "act": "restored", "obj": "ledger"})
        self.recover()

    def _new_job(self, jid, plan, quiet=False):
        class Silent:
            def emit(self, *a, **k):
                pass
        warn = self.settings.get("aur.warn", restore.who(plan["asker"])) / 100
        agents, engines = (("aurora-ask",), (plan["model"],)) if plan.get("kind") == "answer" else \
            (("yield-analyst",), ("mock",))
        job = Job(jid, plan["asker"]["id"], plan["desktop"], "line", agents, engines,
                  float(self.story.get("job_budget", 120)), 10, ledger=Silent() if quiet else self.ledger,
                  warn_at=warn)
        job.ledger = self.ledger
        return job

    @operation
    def recover(self):
        """Finish what was approved, show what was held, and ask only for what nobody was asked yet."""
        raised = {e["data"]["id"] for e in self.ledger.events if e["type"] == "decision.needed"}
        ended = {e["data"]["id"] for e in self.ledger.events if e["type"] == "decision.done"}
        for i, d in list(self.board.decide.items()):
            if i not in raised:
                self.ledger.emit("decision.needed", "aurora", d["desktop"], job=d["job"],
                                 data={"id": i, "title": d["title"], "body": d["body"], "source": "restored"})
        for jid, b in self.bridges.items():          # a worker request made but not yet announced
            for i in [i for i in b.open if i not in raised]:
                item = self.gate.pending[i]
                self.ledger.emit("decision.needed", "yield-analyst", item["desktop"], job=jid,
                                 data={"id": i, "title": item["title"], "body": item["body"], "source": "noca"})
        theirs = {i for b in self.bridges.values() for i in b.open}
        for i in [i for i in self.gate.pending if i not in self.board.announced and i not in theirs]:
            del self.gate.pending[i]          # a hold nobody saw: the step below asks again
        for i, x in list(self.doing.items()):
            if i not in ended:
                self.ledger.emit("decision.done", x["by"]["id"], x["desktop"], job=x["job"],
                                 data={"id": i, "outcome": x["outcome"], "by": x["by"]["id"]})
            try:
                self._run(i, resumed=True)
            except ConnectionError:
                if i in self.doing:      # not held again (the message is out): serve nothing until it is read back
                    raise                # else: already held again, with its Decide item
        for jid, job in self.jobs.items():
            if self.plan[jid].get("kind") == "answer":
                if job.state not in ENDED:
                    from . import answer
                    answer.interrupted(self, job)
                continue
            asked = any(d["job"] == jid for d in self.board.decide.values())
            if job.state in ENDED or job.state == "replan" or asked:
                continue
            if job.state == "queued":
                self._hold_start(job)
            else:
                bridge = self.bridges[jid]
                if job.state == "running":
                    bridge.pull()
                self._after_worker(job)

    # ---- record keeping
    def save_state(self):
        self.ledger.commit("aurora", "end of operation")
        with open(os.path.join(self.folder, "state.json"), "w") as f:
            json.dump({"state": self.ledger.snapshot(), "folders": {}}, f)

    @property
    def noca_mock(self):
        """For tests only: the worker object behind the adapter. No line of the slice reads it."""
        return self.worker.worker

    @noca_mock.setter
    def noca_mock(self, other):
        self.worker.worker = other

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
    def _show(self, item, job, title, kind, then=None, body="", source="gate", calls=None):
        self.board.decide[item["id"]] = {"job": job.id if job else None, "title": title, "kind": kind,
                                         "body": body, "state": job.state if job else None,
                                         "effect": item["effect"], "desktop": item["desktop"],
                                         "owner": item["owner"], **({"calls": calls} if calls else {})}
        for e in self.ledger.events:                  # the person deciding sees the 80 percent warning
            if job and e["type"] == "budget.warn" and e["job"] == job.id:
                self.board.decide[item["id"]]["warning"] = "Budget warning: %d percent used" % round(100 * e["data"]["used"])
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

    def _drop_dead(self):
        """Nothing held for a cancelled or failed job can still be released."""
        for i, spec in list(self.then.items()):
            job = self.jobs.get((spec or {}).get("job"))
            if job and job.state in ("cancelled", "failed"):
                self._drop(i)
                self.ledger.emit("admin.action", "aurora", job.desktop, job=job.id,
                                 data={"cat": "slice", "act": "hold dropped, job over", "obj": i})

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
        if any(j.state not in ENDED and self.plan[i].get("kind") != "answer" for i, j in self.jobs.items()):
            raise perm.Refused("one job at a time in this slice")
        jid = "J%d" % (len(self.jobs) + 1)
        self.plan[jid] = {"asker": encode(p), "desktop": desktop, "text": text}
        self.ledger.commit(p.id, "asked")        # who and what are on record before the job exists
        job = self._new_job(jid, self.plan[jid])
        self.jobs[jid] = self.ledger.watch("job" + jid, job)
        self._bridge(jid)
        self._hold_start(job)
        return job

    def _args(self, job):
        return {"task_id": job.id, "query": self.plan[job.id]["text"], "mode": "sequential"}

    def _hold_start(self, job, again=""):
        p = restore.who(self.plan[job.id]["asker"])
        try:
            self.noca.call(p, "run", job.desktop, self._args(job))
        except gates.Held as h:           # the NOCA adapter holds every run (E0008)
            self._show(h.item, job, "Start the worker%s: %s" % (again, self.plan[job.id]["text"]), "start",
                       {"do": "start", "again": bool(again)})

    def _after_worker(self, job):
        bridge = self.bridges[job.id]
        for item_id in bridge.open:
            if item_id not in self.board.announced:
                item = self.gate.pending[item_id]
                self.plan[job.id].setdefault("calls", {})[item["request_id"]] = json.loads(json.dumps(item["calls"]))
                outside = "" if not item["calls"] else " to " + ", ".join(c["args"].get("to", "?") for c in item["calls"])
                self._show(item, job, "Worker asks: %s%s" % (item["title"], outside), "worker",
                           body=item["body"], source="noca", calls=item["calls"])
        if not bridge.open and job.state == "running" and bridge.draft:
            asks, bridge.asks = bridge.asks, ()
            for wanted in asks:
                self._handoff(job, wanted)
            self._propose(job.id, bridge.draft)
        elif not bridge.open and job.state == "held" and bridge.draft and job.held_effect != "pause":
            self._propose(job.id, bridge.draft)      # restored between the hold and its Decide item

    def agent_of(self, job):
        return self.agent_for(restore.who(self.plan[job.id]["asker"]))

    def _adapter(self, job, tool, args):
        """Which adapter and operation a worker's tool is. None: AURORA offers no such hand."""
        if tool == "send":
            return self.mail, "send"
        if tool == "write" and not self.desk.inside(str(args.get("path", ""))):
            return self.desk, "write_outside"
        return (self.desk, tool) if tool in ("write", "delete", "pay", "grant") else None

    def _hands(self, task, tool, args):
        """The only way a worker touches anything. It did not ask: the gate still decides."""
        job = self.jobs[task]
        try:
            if job.state in ("cancelled", "failed"):
                raise perm.Refused("that job is over")
            return self._effect(job, tool, args, "Held: the worker tried to %s without asking")
        except perm.Refused as why:
            self.ledger.emit("admin.action", self.agent_of(job).id, job.desktop, job=job.id,
                             data={"cat": "worker", "act": "refused", "obj": tool})
            return "refused: %s" % why

    def _effect(self, job, tool, args, title):
        found = self._adapter(job, tool, args)
        if found is None:
            raise perm.Refused("no such tool")
        adapter, op = found
        spec = {"do": "tool", "job": job.id, "tool": tool, "args": args}
        if tool in ("write", "delete"):                  # what the path means now; checked again before doing
            spec["real"] = self.desk.resolve(tool, str(args.get("path", "")))
        for i, old in self.then.items():                 # a retry is not a second payment
            if old == spec and i in self.board.decide:
                return "held"
        try:
            adapter.call(self.agent_of(job), op, job.desktop, args)
        except gates.Held as h:
            self._show(h.item, None, title % tool, "effect", spec,
                       body=json.dumps(args, sort_keys=True), calls=[{"tool": tool, "args": args}])
            return "held"
        return "done"

    def _handoff(self, job, wanted):
        """An effect the worker asks AURORA to carry out: it meets the same gate as any other."""
        args = {"to": wanted["to"], "body": wanted["body"]}
        if self._effect(job, "send", args, "Worker asks to mail " + args["to"].replace("%", "%%")
                        + " (not part of the request): %s") != "held":
            raise perm.Refused("the gate did not hold a send")

    def _propose(self, job_id, text):
        job = self.jobs[job_id]
        agent = self.agent_of(job)
        args = {"channel": self.channel, "text": text}
        try:
            self.buzz(agent).call(agent, "post", job.desktop, args, data_class="internal")
        except gates.Held as h:
            if job.state == "running":
                job.hold(job.agents[0], "Send to %s" % self.channel, kind=h.item["effect"])
            self._show(h.item, job, "Send to %s: %s" % (self.channel, text), "send",
                       {"do": "send", "text": text}, body=text)
            return
        raise perm.Refused("the gate did not hold a send")

    def _hold_send_again(self, job, key, x, args):
        if job.state == "verifying":     # died after submit: the message is out. Keep the record, so that
            return                       # the next start reads the group and finishes the check
        self.gate._approved.pop(x["token"], None)        # an unused yes does not stay usable
        del self.doing[key]
        if job.state == "running":
            self.ledger.emit("admin.action", "aurora", job.desktop, job=job.id,
                             data={"cat": "buzz", "act": "send failed", "obj": self.channel})
            self._propose(job.id, args["text"])          # a new Decide item
            for d in self.board.decide.values():
                if d["job"] == job.id and d["kind"] == "send":
                    d["title"] = "Send to %s (Buzz did not answer, approve again): %s" % (self.channel, args["text"])

    # ---- doing what a person said yes or no to; safe to start again after a kill
    def _run(self, key, resumed=False):
        x = self.doing[key]
        job = self.jobs.get(x["job"] or x["spec"].get("job"))
        do = x["spec"]["do"]
        if do == "deny":
            if job and x["job"] and job.state not in ENDED:
                job.cancel(x["by"]["id"])
        elif do == "start":
            self._run_start(job, x, key)
            del self.doing[key]
            self._after_worker(job)
            return
        elif do == "worker":
            self._run_worker(job, x, key)
            return
        elif do == "send":
            self._run_send(job, x, key)
        elif do in ("budget", "group"):
            self._run_admin(x, key)
        elif do.startswith("team_"):
            from . import team
            team.run(self, x, key)
        elif resumed:       # an effect we cannot read back is never repeated on a guess
            self.ledger.emit("admin.action", "aurora", job.desktop, job=job.id,
                             data={"cat": "slice", "act": "outcome unknown, not repeated", "obj": x["spec"]["tool"]})
        else:
            spec = x["spec"]
            if "real" in spec and self.desk.resolve(spec["tool"], str(spec["args"].get("path", ""))) != spec["real"]:
                self.gate._approved.pop(x["token"], None)
                self.doing.pop(key, None)
                self.ledger.emit("admin.action", "aurora", job.desktop, job=job.id,
                                 data={"cat": "worker", "act": "refused", "obj": "the path changed since it was judged"})
                raise perm.Refused("the path changed since it was judged")
            adapter, op = self._adapter(job, x["spec"]["tool"], x["spec"]["args"])
            adapter.call(self.agent_of(job), op, job.desktop, x["spec"]["args"], approval=x["token"])
        self.doing.pop(key, None)

    def _money(self, job):
        """This run's cost, and (spent by the desktop's other jobs, its budget) if it has a budget."""
        limit = self.story.get("desktop_budget", self.story.get("budget"))     # E0079 stories say "budget"
        limit = self.caps.get(job.desktop, limit)
        spent = sum(j.spent_money for j in self.jobs.values() if j is not job and j.desktop == job.desktop)
        return float(self.story.get("cost", 1)), None if limit is None else (spent, float(limit))

    def _must_afford(self, job):
        try:
            job.afford(*self._money(job))
        except BadMove as why:
            for d in self.board.decide.values():     # Decide shows why the job has not started
                if d["job"] == job.id:
                    d["body"] = "Stopped by budget: %s. Nothing was run. An admin can raise it." % why
            self.ledger.emit("policy.block", "aurora", job.desktop, job=job.id,
                             data={"id": job.id, "rule": str(why)})
            raise perm.Refused("%s; nothing was run" % why)

    @operation
    def set_budget(self, desktop, amount, p):
        """An owner or admin asks for a desktop's budget. The gate holds it: nothing changes until a
        person who may approve an access change says yes in Decide. Returns the Decide item id."""
        perm.check(p, "access", desktop)
        if p.kind != "person":
            raise perm.Refused("only a person sets a budget")
        if type(amount) not in (int, float) or not 0 <= amount < 1e12:
            raise perm.Refused("a budget is a number, zero or more")
        return self._hold_admin(p, "budget.set", desktop, {"desktop": desktop, "amount": float(amount)},
                                "Set the %s budget to %g" % (desktop, amount), {"do": "budget"})

    @operation
    def set_up_group(self, admin, channel_id, plan):
        """The AURORA group in Buzz (who joins, with which role) is one access change: held once, and
        the plan that runs is the plan whose digest was approved. plan: buzz.plan_group's list."""
        perm.check(admin, "access", self.story["desktop"])
        if any(e["type"] == "admin.action" and e["data"].get("act") == "setup_group" for e in self.ledger.events):
            return None
        return self._hold_admin(admin, "buzz.setup_group", self.story["desktop"],
                                {"channel": channel_id, "plan": json.loads(json.dumps(plan))},
                                "Set up the group %s in Buzz with %d members" % (self.story["group"], len(plan) - 1),
                                {"do": "group"})

    def _hold_admin(self, p, op, desktop, args, title, spec):
        spec = dict(spec, op=op, args=args, by=encode(p))
        for i, old in self.then.items():                 # asked twice is held once
            if old == spec and i in self.board.decide:
                return i
        try:
            self.gate.pass_through(p, op, args, "access", desktop)
        except gates.Held as h:
            self._show(h.item, None, title, "effect", spec, body=plain(args))
            return h.item["id"]
        raise perm.Refused("the gate did not hold an access change")

    def _run_admin(self, x, key):
        """Spend the one yes on exactly these bytes, then do it. Safe to run again after a kill."""
        spec = x["spec"]
        desktop, args, p = x["desktop"], spec["args"], restore.who(spec["by"])
        self._regrant(x)
        self.gate.pass_through(p, spec["op"], args, "access", desktop, approval=x["token"])
        if spec["do"] == "budget":
            self.caps[desktop] = args["amount"]
            self.ledger.emit("admin.action", x["by"]["id"], desktop,
                             data={"cat": "budget", "act": "set", "obj": "%s %g" % (desktop, args["amount"])})
            for d in self.board.decide.values():
                if d["desktop"] == desktop and d["body"].startswith("Stopped by budget"):
                    d["body"] = "Budget set to %g by %s. Approve to start." % (args["amount"], x["by"]["id"])
            return
        adapter = self.buzz(p)
        send = self.buzz_mock.as_signer(p.id)
        for op, a in spec["args"]["plan"]:
            a = dict(a, channel=self.channel)
            adapter.validate(adapter.by_name[op], a)
            try:
                send(adapter.build(adapter.by_name[op], a))
            except OSError:
                self.ledger.emit("admin.action", p.id, desktop, data={"cat": "buzz", "act": op + " failed", "obj": self.channel})
                if op == "create_group":
                    continue        # it may exist from a run cut half way: adding members will tell
                del self.doing[key]                  # the yes is spent: hold again
                self._hold_admin(p, spec["op"], desktop, args,
                                 "Set up the group %s in Buzz again" % self.story["group"], {"do": "group"})
                raise
            self.ledger.emit("admin.action", p.id, desktop, data={"cat": "buzz", "act": op, "obj": self.channel})
        self.ledger.emit("admin.action", x["by"]["id"], desktop,
                         data={"cat": "buzz", "act": "setup_group", "obj": self.channel})

    def _regrant(self, x):
        """The person's yes, for these exact bytes, when the process died before using it."""
        self.gate._approved.setdefault(x["token"], tuple(x["grant"]))

    def _release(self, job, x):
        if job.state == "held":
            job.release(restore.who(x["by"]))

    def _run_start(self, job, x, key):
        self._release(job, x)
        cost, desktop = self._money(job)      # paid once for each yes, and before the worker can act
        job.spend(cost, desktop=desktop, ref=key)
        p = restore.who(self.plan[job.id]["asker"])
        bridge = self.bridges[job.id]
        try:
            bridge._call("status")
            started = not x["spec"]["again"] or x.get("ran")
        except (perm.Refused, KeyError):
            started = False
        if not started:
            self._regrant(x)
            self.noca.call(p, "run", job.desktop, self._args(job), approval=x["token"])
            x["ran"] = True
        code = self.worker.code()                       # a worker that runs code of its own
        if code and not x.get("ran_code"):
            hands.run(self, job.id, code)    # killed half way: run again, a held effect asks once
            x["ran_code"] = True
        bridge.pull()

    def _run_send(self, job, x, key):
        agent = self.agent_of(job)
        adapter = self.buzz(agent)
        args = {"channel": self.channel, "text": x["spec"]["text"]}
        approved = x["grant"][0]
        self._release(job, x)
        if job.state in ENDED or job.state == "replan":
            return
        x["before"] = x.get("before") if x.get("before") is not None else self.plan[job.id].get("before")
        try:
            seen = adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})
            if x["before"] is None:
                # kept with the job, not the yes: a send that landed but was not answered is not sent twice
                x["before"] = self.plan[job.id]["before"] = [e["id"] for e in seen]
                self.ledger.commit("aurora", "before the send")
            sent = any(e["id"] not in x["before"] and e["pubkey"] == agent.id and
                       gates.digest("buzz.post", {"channel": self.channel, "text": e["content"]}) == approved
                       for e in seen)
            if not sent and job.state == "running":
                self._regrant(x)
                adapter.call(agent, "post", job.desktop, args, approval=x["token"], data_class="internal")
            try:                             # read before the job leaves "running", so it can be held
                back = self._read_back(job)
            except OSError:
                adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})   # away: raises
                try:
                    back = self._read_back(job)
                except OSError:
                    back = []        # Buzz answers, the checker still cannot read: a failed check (E0073)
        except OSError as why:       # refused, hung, or the relay is not there
            held = job.state == "running"
            self._hold_send_again(job, key, x, args)
            if not held:
                raise
            raise ConnectionError("Buzz could not be reached; the send is held again: %s" % why) from why
        self.gate._approved.pop(x["token"], None)
        if job.state == "running":
            job.submit(job.agents[0], args["text"])
        job.result = args["text"]
        self.verify(job.id, approved, set(x["before"]), back)

    # ---- whether a person may say yes to what a worker asked for (one workspace setting, E0078)
    def answer_mode(self):
        return self.settings.get(worker_answer.KEY, perm.Principal("aurora", "Owner"))

    def _why_not(self, calls):
        return worker_answer.why_not(self.answer_mode(), calls, self.story.get("worker_scope", []))

    def _worker_rule(self, p, job_id, request_id, op="respond"):
        calls = self.plan.get(job_id, {}).get("calls", {}).get(request_id)
        return None if op == "answer" and not calls else self._why_not(calls)     # a question is not an action

    def approvable(self, item_id):
        d = self.board.decide[item_id]
        if d["kind"] != "worker" and not d.get("calls"):
            return True                       # AURORA's own start and send, shown whole to the person
        return self._why_not(d.get("calls")) is None

    @operation
    def set_worker_requests(self, mode, p):
        perm.signed_in(p)
        self.settings.set(worker_answer.KEY, p, mode, src="ask")

    @operation
    def retry(self, job_id, p):
        """Replan: a person has fixed what the checker could not read, and the worker goes again."""
        job = self.jobs[job_id]
        job.retry(p)
        self.plan[job_id].pop("before", None)
        self.plan[job_id].update(cursor=0, open={}, seen=[], steps=[], steps_plan={}, draft=None, asks=[])
        self.plan[job_id].pop("before", None)
        self._bridge(job_id)
        self._hold_start(job, " again")

    def _decidable(self, item_id):
        d = self.board.decide.get(item_id)
        if d is None:
            raise perm.Refused("nothing to decide")
        job = self.jobs.get(d["job"])
        if job and job.state != d["state"]:          # a cancelled job's item mints no token
            self._drop(item_id)
            raise perm.Refused("that job is %s now" % job.state)
        return d, job

    def refused_try(self, act, item_id, who, why):
        """Only a signed-in caller is recorded: an unsigned one has no name to sign for."""
        if not isinstance(who, perm.Principal) or not who.authenticated:
            return
        item = str(item_id)[:40]
        d = self.board.decide.get(item, {})
        self.ledger.emit("policy.block", who.id, d.get("desktop", self.story["desktop"]), job=d.get("job"),
                         data={"id": item, "rule": "%s refused: %s" % (act, str(why)[:200])})

    @operation
    @refusals_recorded("approve")
    def approve(self, item_id, approver):
        d, job = self._decidable(item_id)
        if not self.approvable(item_id):
            perm.signed_in(approver)
            self.ledger.emit("admin.action", approver.id, d["desktop"], job=d["job"],
                             data={"cat": "noca", "act": "approve.refused", "obj": item_id})
            raise perm.Refused(self._why_not(d.get("calls")))
        if d["kind"] == "start" and perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):
            self._must_afford(job)          # the start is the first effect; the item stays open
        if d["kind"] == "worker":
            if not perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):
                raise perm.Refused("this person may not decide it")
            self._answer_worker(item_id, d, approver, "approve")
            return job
        self._decided(item_id, d, approver, "approved", self.then[item_id])
        return job

    def _decided(self, item_id, d, approver, outcome, spec):
        """The answer and what it will do reach the Ledger in one entry, then it is done."""
        self.ledger.record = False
        try:
            token = self.gate.approve(item_id, approver) if outcome == "approved" else None
            self.doing[item_id] = {"spec": spec, "job": d["job"], "desktop": d["desktop"], "by": encode(approver),
                                   "outcome": outcome, "token": token,
                                   "grant": list(self.gate._approved[token]) if token else None}
            self._drop(item_id)
        finally:
            self.ledger.record = True
        self.ledger.emit("decision.done", approver.id, d["desktop"], job=d["job"],
                         data={"id": item_id, "outcome": outcome, "by": approver.id})
        self._run(item_id)

    # ---- a person's answer to a worker's own request: in the Ledger first, then NOCA, read back
    def _answer_worker(self, item_id, d, approver, decision):
        bridge = self.bridges[d["job"]]
        self.ledger.record = False
        try:
            outcome = {"approve": "approved", "deny": "denied"}[decision]
            self.doing[item_id] = {"spec": {"do": "worker", "decision": decision, "rid": bridge.open.pop(item_id)},
                                   "job": d["job"], "desktop": d["desktop"], "by": encode(approver),
                                   "outcome": outcome, "token": None, "grant": None}
            self._drop(item_id)
        finally:
            self.ledger.record = True
        self.ledger.emit("decision.done", approver.id, d["desktop"], job=d["job"],
                         data={"id": item_id, "outcome": outcome, "by": approver.id})
        self._run(item_id)

    def _run_worker(self, job, x, key):
        bridge, who, rid = self.bridges[job.id], restore.who(x["by"]), x["spec"]["rid"]
        if job.state not in ENDED:
            state = bridge._call("status")
            if any(r["id"] == rid and r["status"] == "pending" for r in state["requests"]):
                bridge._approved("respond", who, request_id=rid, decision=x["spec"]["decision"])
            if not bridge.open:
                self._release(job, x)
                if state["status"] == "awaiting_input":
                    try:
                        bridge._approved("resume", who)
                    except perm.Refused:
                        if job.state == "running":
                            job.hold(job.agents[0], "the worker did not resume", kind="outside_write")
                        del self.doing[key]
                        raise
        del self.doing[key]
        if job.state not in ENDED and not bridge.open:
            bridge.pull()
            self._after_worker(job)

    @operation
    @refusals_recorded("deny")
    def deny(self, item_id, approver):
        d, job = self._decidable(item_id)
        if not perm.may_refuse(approver, d["owner"], d["effect"], d["desktop"]):
            raise perm.Refused("this person may not decide it")
        if d["kind"] == "worker":
            if self.answer_mode() != "refuse-only":        # out of scope is a plain no: the job goes on
                self._answer_worker(item_id, d, approver, "deny")
                return job
            # refuse only (E0072): stop the worker first; if NOCA does not stop, the item stays
            self.bridges[job.id]._call("stop")
            for i in [i for i, x in self.board.decide.items() if x["job"] == job.id]:
                self._drop(i)
                self.ledger.emit("decision.done", approver.id, d["desktop"], job=job.id,
                                 data={"id": i, "outcome": "denied", "by": approver.id})
            job.give_up(approver.id)
            return job
        self._decided(item_id, d, approver, "denied", {"do": "deny"})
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
    def source(self):
        """AURORA's own read of the story's file. Never the worker: it is what is being checked."""
        with open(os.path.join(self.story["folder"], self.story["file"])) as f:
            return json.load(f)

    def _read_back(self, job):
        """The group as the checker, never the job's own agent, sees it."""
        checker = perm.Principal("checker", "Member", kind="agent", owner=job.asked_by,
                                 desktops=frozenset({job.desktop}))
        return self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": self.channel})

    def verify(self, job_id, approved_digest, before, seen=None):
        """Read the group back. Pass only if one new message of this agent is exactly what was approved
        and says what the source file says. The checker reads the file itself, not the worker's copy."""
        job = self.jobs[job_id]
        agent = self.agent_of(job)
        if seen is None:
            try:    # evidence that cannot be read is a failed check, never a crash that strands the job (E0073)
                seen = self._read_back(job)
            except OSError:
                seen = []
        new = [e for e in seen if e["id"] not in before and e["pubkey"] == agent.id]
        same = [e for e in new if gates.digest("buzz.post", {"channel": self.channel, "text": e["content"]})
                == approved_digest]
        try:
            facts = dict(self.source(), supplier=self.story["supplier"])
            wanted = [str(facts[k]).strip() for k in self.story["facts"]]
            said = bool(new and wanted) and all(wanted) and all(      # an empty list compares nothing
                re.search(r"(?<![\w.])%s(?!\w|\.\d)" % re.escape(w), new[0]["content"]) for w in wanted)
        except (OSError, ValueError, KeyError, TypeError):
            said = False                 # the source cannot be read: nothing is confirmed
        ok = len(new) == 1 and len(same) == 1 and said
        found = ["%d new message(s) in %s" % (len(new), self.channel),
                 "approved digest %s, matching message(s) %d" % (approved_digest[:12], len(same)),
                 "source facts present: %s" % said]
        self.board.evidence[job_id] = found
        job.check("checker", ok, found, verified_steps=range(len(job.steps)) if ok else ())
        return ok

    # ---- the assistant path: plain sentences for asking, deciding, and settings
    def _one(self, named):
        if named:
            return named.upper()
        if len(self.board.decide) != 1:
            raise perm.Refused("%d decisions are open; name one" % len(self.board.decide))
        return next(iter(self.board.decide))

    def _named(self, m):
        """An approval names its action (E0069): a bare yes never releases whatever happens to be held."""
        if m[1]:
            return m[1].upper()
        kind = "start" if m[2] else m[3].lower() if m[3] else "send"
        if m[4] and channel_of(m[4]) != self.channel:
            raise perm.Refused("that is not the group of the held send")
        kinds = ("worker", "effect") if kind == "request" else (kind,)
        found = [i for i, d in self.board.decide.items() if d["kind"] in kinds]
        if len(found) != 1:
            raise perm.Refused("%d decisions match; name one" % len(found))
        return found[0]

    def _spoken(self, act, name, p):
        try:
            return name()
        except perm.Refused as why:
            self.refused_try(act, "unnamed", p, why)
            raise

    def say(self, text, p, desktop=None):
        perm.signed_in(p)
        if p.kind != "person":
            raise perm.Refused("only a person speaks here")
        t = " ".join(str(text).split()).rstrip(".!")
        m = re.fullmatch(r"(?:approve (d\d+)|(?:approve )?(start the worker)|approve the (start|send|request)"
                         r"|(?:approve )?send it to (.+))", t, re.I)
        if m:
            self.approve(self._spoken("approve", lambda: self._named(m), p), p)
        elif (m := re.fullmatch(r"(?:deny|refuse|reject|do not send it)(?: (d\d+))?", t, re.I)):
            self.deny(self._spoken("deny", lambda: self._one(m[1]), p), p)
        elif (value := worker_answer.phrase(t)):
            self.set_worker_requests(value, p)
        elif re.fullmatch(r"run it again", t, re.I):
            stuck = [j for j, job in self.jobs.items() if job.state == "replan"]
            if not stuck:
                raise perm.Refused("no job is waiting for a new plan")
            self.retry(stuck[-1], p)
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
            jobs, waiting, len(self.buzz_mock.log), len(self.mail_out) + self.worker.sent(),
            " | air-gapped" if self.airgapped() else "")
