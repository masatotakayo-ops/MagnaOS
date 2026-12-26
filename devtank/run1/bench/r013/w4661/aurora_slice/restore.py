"""A Slice that survives its process dying: every job, Decide item, and gate hold is rebuilt from the
signed Work Ledger, and half-done operations are finished, without a second send or a second question.

Three rules. A person's answer is in the Ledger before anything acts on it: the gate commits every
watched object, the answer with them, before an adapter reaches the outside. Before an effect
that can be read back (the group, the worker task), read it back. An effect that cannot be read back
(mail) is tried once: if the process died around it, the Ledger says "outcome unknown", never resends.

MOCK: the outside world (NOCA, Buzz, mail) is kept in DIR/mock-world, because a real relay, worker
host, and mail server do not forget when AURORA restarts."""
import fcntl, itertools, json, os, re, tempfile
from dataclasses import asdict

from aurora_contracts import events, gate as gates, permissions as perm
from aurora_contracts.job import Job, Step
from . import core, ed25519
from .ledger import WorkLedger, check_folder, flatten

END = ("done", "failed", "cancelled")
LIFE = {"running": ("worker.started", "worker.released", "verify.fail"), "held": ("worker.held",),
        "verifying": ("worker.done",), "done": ("verify.pass",), "cancelled": ("job.cancelled",),
        "failed": ("job.failed",)}
NAMES = {t for types in LIFE.values() for t in types} | {"job.created"}

def recorded(state, name):
    """The attributes the Ledger holds for one watched object (the reverse of ledger.flatten)."""
    out, mine = {}, [(k[len(name) + 1:], v) for k, v in state.items() if k.startswith(name + ".")]
    for k, v in mine:
        if "[" not in k:
            out[k] = json.loads(json.dumps(v))
    for k, v in mine:
        if "[" in k:
            attr, key = k.split("[", 1)
            out.setdefault(attr, {})[key[:-1]] = json.loads(json.dumps(v))
    return out

def who(p):
    d = asdict(p)
    return {k: sorted(v) if isinstance(v, frozenset) else v for k, v in d.items()}

def person(d):
    return perm.Principal(**{k: frozenset(v) if isinstance(v, list) else v for k, v in d.items()})

def heal(folder):
    """A death between an entry and its head leaves one signed entry too many, or half a line.
    Only those two shapes are repaired; anything else is left for check_folder to refuse."""
    path, head_path = os.path.join(folder, "ledger.jsonl"), os.path.join(folder, "head.json")
    if not os.path.exists(path):
        return
    data = open(path, "rb").read()
    if data and not data.endswith(b"\n"):
        data = data[:data.rfind(b"\n") + 1]
        with open(path, "wb") as f:
            f.write(data)
    lines = data.splitlines()
    if not lines and not os.path.exists(head_path):
        os.remove(path)                        # died inside the very first entry
        return
    head = json.load(open(head_path)) if os.path.exists(head_path) else {"count": 0, "head": ""}
    if len(lines) != head["count"] + 1:
        return
    secret = open(os.path.join(folder, "ledger.key"), "rb").read()
    pub = ed25519.public(secret)
    prev = events.Ledger._hash(json.loads(lines[-2])) if len(lines) > 1 else ""
    last = json.loads(lines[-1])
    if head["head"] != prev or last["prev"] != prev or not ed25519.verify(pub, events._body(last), bytes.fromhex(last["sig"])):
        return
    new = {"count": len(lines), "head": events.Ledger._hash(last)}
    new["sig"] = ed25519.sign(secret, json.dumps(new, sort_keys=True).encode(), pub).hex()
    with open(head_path + ".tmp", "w") as f:
        json.dump(new, f)
    os.replace(head_path + ".tmp", head_path)

class DurableLedger(WorkLedger):
    def watch(self, name, obj):
        """Fill the object from the record before it is watched, or the first commit would wipe it."""
        if name in ("gate", "settings", "ask") or name.startswith("job"):
            was = recorded(self._last, name)
            if name == "gate" and was:
                obj.pending = was["pending"]
                obj._approved = {k: tuple(v) for k, v in was["_approved"].items()}
            elif name == "settings" and was:
                obj.values = {tuple(k.split("|")): v for k, v in was["values"].items()}
                obj.locks, obj.history = was["locks"], was["history"]
            elif name == "ask" and was:
                obj.done = was["done"]
            elif was:
                obj.__dict__.update(was, agents=tuple(was["agents"]), engines=tuple(was["engines"]),
                                    steps=[Step(**s) for s in was["steps"]])
            if name == "gate":
                used = [int(n) for e in self.events for n in re.findall(r'\bD(\d+)\b', json.dumps(e["data"]))]
                obj._n = itertools.count(max(used, default=0) + 1)
        return super().watch(name, obj)

class DurableSlice(core.Slice):
    LEDGER, RESTORES = DurableLedger, True

    def __init__(self, story=None, folder=None):
        folder = folder or tempfile.mkdtemp(prefix="aurora-ledger-")
        os.makedirs(folder, exist_ok=True)
        self._lock = open(os.path.join(folder, "lock"), "w")
        try:                                   # two processes on one ledger would both send
            fcntl.flock(self._lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise perm.Refused("another process is running this ledger")
        heal(folder)
        self._mail = None
        super().__init__(story, folder)
        self._mount_world()
        if self.keep["asks"] or self.board.decide or self.gate.pending:
            with self.fenced():
                self._restore()
            self.save_state()

    def new_board(self):
        board = core.Board()
        was = recorded(self.ledger._last, "board")
        board.decide, board.evidence = was.get("decide", {}), was.get("evidence", {})
        board.announced = set(was.get("announced", []))
        was = recorded(self.ledger._last, "keep")
        self.keep = {k: was.get(k, {}) for k in ("asks", "todo", "go", "sent", "handed", "mailed")}
        self.ledger.watched["keep"] = lambda: {"keep.%s%s" % (a, k): v for a, d in self.keep.items()
                                               for k, v in [("", {})] + [("[%s]" % k, v) for k, v in d.items()]}
        return board

    def close(self):
        self._lock.close()

    # ---- the mock outside world
    def _mount_world(self):
        world = os.path.join(self.folder, "mock-world")
        os.makedirs(world, exist_ok=True)
        path = os.path.join(world, "world.json")
        noca, buzz, out = self.noca_mock, self.buzz_mock, self.mail_out
        if os.path.exists(path):
            w = json.load(open(path))
            noca.tasks, buzz.log = w["tasks"], w["buzz"]
            noca.outbound[:], out[:] = w["outbound"], w["mail"]

        def save():
            with open(path + ".tmp", "w") as f:
                json.dump({"tasks": noca.tasks, "buzz": buzz.log, "outbound": noca.outbound, "mail": out}, f)
            os.replace(path + ".tmp", path)

        def kept(call):
            def run(req):
                reply = call(req)
                save()
                return reply
            return run

        signer = type(buzz).as_signer.__get__(buzz)
        buzz.as_signer = lambda pubkey: kept(signer(pubkey))
        self.noca.transport, self.mail.transport = kept(noca), kept(out.append)

    # ---- record what core would keep only in memory
    def ask(self, text, p, desktop=None):
        n = "J%d" % (len(self.jobs) + 1)
        perm.signed_in(p)
        self.keep["asks"][n] = {"by": who(p), "text": text, "desktop": desktop}
        try:
            job = super().ask(text, p, desktop)
        except Exception:
            if n not in self.jobs:
                del self.keep["asks"][n]
            raise
        self._watch_bridge(job.id)
        return job

    def _watch_bridge(self, job_id):
        bridge = self.plan[job_id]["bridge"]
        self.ledger.watched["bridge" + job_id] = lambda: flatten("bridge" + job_id, bridge)

    def _show(self, item, job, title, kind, then=None, body="", source="gate"):
        spec = {"kind": kind, "job": job and job.id, "digest": item["digest"], "requester": item["requester"],
                "desktop": item["desktop"], "body": body}
        if kind == "effect" and self._mail:
            job_id, wanted = self._mail
            spec.update(mail={"to": wanted["to"], "body": wanted["body"]}, of=job_id)
            self.keep["handed"]["%s %s %s" % (job_id, wanted["to"], wanted["body"])] = item["id"]
        self.keep["todo"][item["id"]] = spec
        super()._show(item, job, title, kind, None, body, source)

    def _handoff(self, job, wanted):
        self._mail = (job.id, wanted)
        try:
            super()._handoff(job, wanted)
        finally:
            self._mail = None

    def _after_worker(self, job):
        bridge = self.plan[job.id]["bridge"]
        for item_id in bridge.open:
            if item_id not in self.board.announced:
                item = self.gate.pending[item_id]
                outside = "" if not item["calls"] else " to " + ", ".join(c["args"].get("to", "?") for c in item["calls"])
                self._show(item, job, "Worker asks: %s%s" % (item["title"], outside), "worker",
                           body=item["body"], source="noca")
        if not bridge.open and job.state == "running" and bridge.draft and job.id not in self.keep["sent"]:
            for w in bridge.asks:            # the list is cleared only when every one is in Decide
                if "%s %s %s" % (job.id, w["to"], w["body"]) not in self.keep["handed"]:
                    self._handoff(job, w)
            bridge.asks = ()
            self._propose(job.id, bridge.draft)

    def _offer_send(self, job):
        bridge, agent = self.plan[job.id]["bridge"], self.plan[job.id]["agent"]
        if job.state == "running":
            return self._after_worker(job)
        args = {"channel": self.channel, "text": bridge.draft}
        try:                                   # held already: ask the gate again, do not hold twice
            self.buzz(agent).call(agent, "post", job.desktop, args, data_class="internal")
        except gates.Held as h:
            self._show(h.item, job, "Send to %s: %s" % (self.channel, bridge.draft), "send", body=bridge.draft)

    # ---- answering: written down first, then carried out by one path, live or after a restart
    @core.operation
    def approve(self, item_id, approver):
        return self._answer(item_id, approver, "approve")

    @core.operation
    def deny(self, item_id, approver):
        return self._answer(item_id, approver, "deny")

    def _answer(self, item_id, p, verb):
        d, job = self._decidable(item_id)
        if not perm.may_approve(p, d["owner"], d["effect"], d["desktop"]):
            raise perm.Refused("this person may not decide it")
        spec = self.keep["todo"].get(item_id) or {"kind": d["kind"], "job": d["job"]}
        self.keep["go"][item_id] = dict(spec, verb=verb, by=who(p))
        try:
            self._go(item_id)
        except perm.Refused:
            if item_id in self.board.decide:   # refused before anything happened: not answered
                self.keep["go"].pop(item_id, None)
            raise
        return self.jobs.get(d["job"])

    def _asked(self, etype, item_id):
        return any(e["type"] == etype and e["data"]["id"] == item_id for e in self.ledger.feed())

    def _done(self, item_id, g, p, outcome):
        if not self._asked("decision.done", item_id):
            self.ledger.emit("decision.done", p.id, g["desktop"], job=g["job"],
                             data={"id": item_id, "outcome": outcome, "by": p.id})

    def _go(self, item_id):
        g = self.keep["go"][item_id]
        p, job = person(g["by"]), self.jobs.get(g["job"])
        if g["kind"] == "worker":
            return self._go_worker(item_id, g, p, job)
        if g["verb"] == "approve":
            token = "ok-" + item_id
            if item_id in self.gate.pending:
                token = self.gate.approve(item_id, p)
        self._done(item_id, g, p, {"approve": "approved", "deny": "denied"}[g["verb"]])
        self._drop(item_id)
        if g["verb"] == "deny":
            if job and job.state not in END:
                job.cancel(p.id)
        elif g["kind"] == "start":
            self._run(job, g, token)
        elif g["kind"] == "send":
            if job.state == "held":
                job.release(p)
            self._send(job, g, token)
        elif "mail" in g:
            self._mail_once(item_id, g, token)
        self.keep["go"].pop(item_id, None)

    def _arm(self, token, g):
        """The yes was spent but the effect never happened: the same yes still covers the same bytes."""
        self.gate._approved[token] = (g["digest"], g["requester"], g["desktop"])

    def _task(self, job, p):
        """Read back from NOCA through its own status command: None if it never got the task."""
        try:
            out = self.noca.call(p, "status", job.desktop, {"task_id": job.id})
        except KeyError:                    # the mock's answer for a task it does not know
            return None
        return out["data"] if out.get("ok") else None

    def _run(self, job, g, token):
        bridge = self.plan[job.id]["bridge"]
        if job.state in END:
            return
        if self._task(job, person(g["by"])) is None:     # read back: has the worker got this task?
            self._arm(token, g)
            args = {"task_id": job.id, "query": self.plan[job.id]["text"], "mode": "sequential"}
            self.noca.call(person(g["by"]), "run", job.desktop, args, approval=token)
        self.gate._approved.pop(token, None)
        if not job.spent_requests:
            job.spend()
        self._continue(job)

    def _send(self, job, g, token):
        if job.state in END:
            return
        agent = self.plan[job.id]["agent"]
        text = g["body"]
        args, adapter = {"channel": self.channel, "text": text}, self.buzz(agent)
        try:
            seen = adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})
            sent = self.keep["sent"].get(job.id)
            if not sent or sent["digest"] != g["digest"]:
                sent = self.keep["sent"][job.id] = {"digest": g["digest"], "before": [e["id"] for e in seen]}
            there = any(e["id"] not in sent["before"] and e["pubkey"] == agent.id and e["content"] == text for e in seen)
            if job.state in ("running", "held") and not there:
                self._arm(token, g)
                adapter.call(agent, "post", job.desktop, args, approval=token, data_class="internal")
        except ConnectionError:
            self.gate._approved.pop(token, None)
            self.keep["sent"].pop(job.id, None)
            self.keep["go"] = {k: v for k, v in self.keep["go"].items() if v["job"] != job.id}
            self._propose(job.id, text)
            raise
        self.gate._approved.pop(token, None)
        if job.state == "running":
            job.submit(job.agents[0], text)
        if job.state == "verifying":
            self.verify(job.id, g["digest"], set(sent["before"]))

    def _mail_once(self, item_id, g, token):
        args, agent = g["mail"], self.plan[g["of"]]["agent"]
        if item_id in self.keep["mailed"]:
            self.gate._approved.pop(token, None)
            self.ledger.emit("admin.action", "aurora", g["desktop"],
                             data={"cat": "mail", "act": "outcome unknown, not resent", "obj": args["to"]})
            return
        self.keep["mailed"][item_id] = args["to"]
        self._arm(token, g)
        self.mail.call(agent, "send", g["desktop"], dict(args), approval=token)

    def _go_worker(self, item_id, g, p, job):
        bridge = self.plan[job.id]["bridge"]
        task = self._task(job, p)
        waiting = any(r["status"] == "pending" for r in task["requests"])
        if item_id in bridge.open and waiting and item_id in self.gate.pending:
            bridge.decide(item_id, p, decision=g["verb"])
            self._drop(item_id)
            self._after_worker(job)
        else:                                  # NOCA has the answer: finish the record, then resume
            bridge.open.pop(item_id, None)
            self._done(item_id, g, p, {"approve": "approved", "deny": "denied"}[g["verb"]])
            self._drop(item_id)
            if job.state == "held" and not bridge.open and not bridge.draft:   # not the send's hold
                job.release(p)
            if task["status"] == "awaiting_input" and not bridge.open:
                bridge._approved("resume", p)
            self._continue(job)
        self.keep["go"].pop(item_id, None)

    # ---- restart
    def _continue(self, job):
        """Carry a live job to its next question, from wherever its record stops."""
        bridge = self.plan[job.id]["bridge"]
        if job.state in ("queued", "running"):
            bridge.cursor, bridge.seen_steps = 0, list(bridge.seen_steps)[:len(job.steps)]
            bridge.pull()
        if job.state in ("queued", "running"):
            self._after_worker(job)
        elif job.state == "held" and bridge.open:
            self._after_worker(job)
        elif job.state == "held" and not bridge.draft:   # died while the worker was asking
            bridge.pull()
            self._after_worker(job)
        elif job.state == "held" and not any(d["job"] == job.id for d in self.board.decide.values()):
            self._offer_send(job)

    def _repair_events(self, job):
        """A death between a state change and its event: say the event now."""
        mine = [e for e in self.ledger.feed() if e["job"] == job.id]
        life = [e["type"] for e in mine if e["type"] in NAMES]
        if not life:
            self.ledger.emit("job.created", job.asked_by, job.desktop, job=job.id, data={"id": job.id})
            life = ["job.created"]
        if job.state != "queued" and life[-1] not in LIFE[job.state]:
            agent, data = job.agents[0], {"id": job.id}
            if job.state == "running":
                etype = {"worker.held": "worker.released", "worker.done": "verify.fail"}.get(life[-1], "worker.started")
                if etype == "worker.started":
                    data["name"] = agent
            else:
                etype = LIFE[job.state][0]
                if etype == "worker.held":
                    data["effect"] = "Send to %s" % self.channel
            self.ledger.emit(etype, agent, job.desktop, job=job.id, data=data)
        for i in range(sum(e["type"] == "worker.step" for e in mine), len(job.steps)):
            self.ledger.emit("worker.step", job.agents[0], job.desktop, job=job.id,
                             data={"id": job.id, "index": i + 1, "total": max(2, len(job.steps)), "label": job.steps[i].label})

    def _restore(self):
        for job_id, a in list(self.keep["asks"].items()):
            p = person(a["by"])
            if not recorded(self.ledger._last, "job" + job_id) and not any(e["job"] == job_id for e in self.ledger.feed()):
                del self.keep["asks"][job_id]          # nothing was made yet: ask again
                self.ask(a["text"], p, a["desktop"])
                continue
            job = Job.__new__(Job)
            job.ledger = self.ledger
            if not recorded(self.ledger._last, "job" + job_id):
                job = Job(job_id, p.id, a["desktop"] or self.story["desktop"], "line", ("yield-analyst",), ("mock",),
                          1.0, 10, ledger=events.Ledger(lambda a, b: "", lambda a, b, s: True))
                job.ledger = self.ledger
            self.jobs[job_id] = self.ledger.watch("job" + job_id, job)
            bridge = core.DraftBridge(self.noca, job, p, "yield-analyst")
            was = recorded(self.ledger._last, "bridge" + job_id)
            if was:
                was["seen_requests"] = set(was["seen_requests"])
                bridge.__dict__.update(was)
            self.plan[job_id] = {"agent": self.agent_for(p), "bridge": bridge, "text": a["text"]}
            self._watch_bridge(job_id)
        for job in self.jobs.values():
            self._repair_events(job)
        # a hold nobody was told of was never asked: forget it and let it be raised again
        shown = set(self.board.decide) | set(self.keep["go"])
        shown |= {e["data"]["id"] for e in self.ledger.feed() if e["type"] == "decision.needed"}
        for item_id in [i for i in self.gate.pending if i not in shown]:
            del self.gate.pending[item_id]
        for job_id in self.jobs:
            bridge = self.plan[job_id]["bridge"]
            for item_id in [i for i in bridge.open if i not in shown and i not in self.gate.pending]:
                bridge.seen_requests.discard(bridge.open.pop(item_id))
        for item_id, d in list(self.board.decide.items()):
            job = self.jobs.get(d["job"])
            if job and job.state in END and item_id not in self.keep["go"]:
                self._drop(item_id)
            elif not self._asked("decision.needed", item_id):
                g = self.keep["todo"].get(item_id, {})
                self.ledger.emit("decision.needed", g.get("requester", d["owner"]), d["desktop"], job=d["job"],
                                 data={"id": item_id, "title": d["title"], "body": d["body"], "source": "gate"})
        for item_id in list(self.keep["go"]):
            if item_id in self.keep["go"]:
                self._go(item_id)
        for job in self.jobs.values():
            if job.state in END:
                continue
            if job.state == "verifying":
                sent = self.keep["sent"][job.id]
                self.verify(job.id, sent["digest"], set(sent["before"]))
            elif job.state == "queued" and self._task(job, self.plan[job.id]["bridge"].who) is None:
                if not any(d["job"] == job.id for d in self.board.decide.values()):
                    self._offer_start(job)
            else:
                self._continue(job)
        self._announce_all()

    def _offer_start(self, job):
        p, text = self.plan[job.id]["bridge"].who, self.plan[job.id]["text"]
        args = {"task_id": job.id, "query": text, "mode": "sequential"}
        try:
            self.noca.call(p, "run", job.desktop, args)
        except gates.Held as h:
            self._show(h.item, job, "Start the worker: %s" % text, "start")
