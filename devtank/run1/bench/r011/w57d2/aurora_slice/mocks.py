"""Stand-ins for everything that cannot run here, and the only list of what was mocked.

A stand-in replaces one thing: the adapter's transport. The adapter, gate, and ledger are the
master's own. An adapter with no stand-in is sealed: it refuses. The list of mocks is signed into
the Work Ledger and read back from it; nobody writes it by hand."""
import copy, json, os, socket, subprocess, sys
from contextlib import contextmanager
from aurora_contracts import events, gate as gates, permissions as perm
from aurora_contracts.adapters import ALL

with open(os.path.join(os.path.dirname(__file__), "data", "noca_recorded.json")) as _f:
    RECORDED = json.load(_f)        # replies real NOCA 0807956 printed, with a stub model

STORY = {"Write the report file": "Reply to Hartwell with the new delivery date",
         "report.txt": "outbox/hartwell-reply.txt",
         "APPROVED-EFFECT": "Hartwell order 4471 ships on Friday.",
         "Report written": "Reply written"}

def _swap(x, table):
    if isinstance(x, dict):
        return {k: _swap(v, table) for k, v in x.items()}
    if isinstance(x, list):
        return [_swap(v, table) for v in x]
    return table.get(x, x) if isinstance(x, str) else x

class StandInNoca:
    """One worker and its desktop. It replays the recorded run for the approve or the deny answer,
    and refuses what NOCA refuses: an unknown task or request, and resume before an answer."""
    def __init__(self):
        self.tasks = {}

    def _reply(self, task, decision, i):
        return _swap(copy.deepcopy(RECORDED[decision][i]["out"]), dict(STORY, t1=task))

    def __call__(self, req):
        op = req["argv"][1]
        flags = {k[2:].replace("-", "_"): v for k, v in (a.split("=", 1) for a in req["argv"][2:])}
        task = flags["task_id"]
        no = {"command": op, "task_id": task, "ok": False, "error": "stand-in refuses %s" % op}
        if op == "run":
            if task in self.tasks:
                return no
            self.tasks[task] = {"answer": None, "resumed": False}
            return self._reply(task, "approve", 0)
        t = self.tasks.get(task)
        if t is None:
            return no
        answer = t["answer"] or "approve"
        if op == "events":
            out = self._reply(task, answer, 1)
            if t["resumed"]:
                out["data"]["events"] += self._reply(task, answer, 5)["data"]["events"]
            out["data"]["events"] = [e for e in out["data"]["events"] if e["seq"] > int(flags["after"])]
            return out
        if op == "status":
            return self._reply(task, answer, 6 if t["resumed"] else 2)
        if op == "respond":
            asked = self._reply(task, "approve", 2)["data"]["requests"][0]["id"]
            if t["answer"] or flags.get("request_id") != asked or flags.get("decision") not in RECORDED:
                return no           # this story asks for a tool approval, never a free answer
            t["answer"] = flags["decision"]
            return self._reply(task, t["answer"], 3)
        if op == "resume":
            if not t["answer"] or t["resumed"]:
                return no
            t["resumed"] = True
            return self._reply(task, answer, 4)
        return no

class StandInBuzz:
    """An in-memory relay. Events are kept, never delivered to anyone."""
    def __init__(self):
        self.sent = []

    def __call__(self, req):
        if "query" in req:
            rooms = req["query"][0]["#h"]
            return [e for e in self.sent if any(["h", r] in e["tags"] for r in rooms)]
        self.sent.append(copy.deepcopy(req))
        return {"ok": True, "n": len(self.sent)}

def stand_in_hover(req):
    return "Allow"                  # an Allow releases nothing: the gate keeps its own verdict

# component -> (what it replaces, why it is not the real one, how to build the stand-in)
STAND_INS = {
    "noca": ("NOCA worker, its desktop, and its model",
             "no KVM or GPU here; replays real NOCA 0807956 output recorded with a stub model", StandInNoca),
    "buzz": ("Buzz relay", "the slice is one process with no server", StandInBuzz),
    "hover": ("Hover safety check", "its code is not part of the slice package", lambda: stand_in_hover),
}

# Each thing the bench cannot run -> the stand-in that covers it, or None: the slice never reaches it.
NOT_RUN_HERE = {"GPU": "noca", "KVM": "noca", "real NOCA desktops": "noca",
                "Incus": None,       # AgentVerse projects: the agentverse adapter is sealed
                "macOS": None}       # Skyfall: the skyfall adapter is sealed

def _sealed(name):
    def send(req):
        raise perm.Refused("%s is not wired in this slice: no stand-in, no live component" % name)
    return send

class World:
    """All ten adapters on one gate and one ledger. Build it before the first effect."""
    def __init__(self, ledger, gate=None, places=None, people=None, desktop="plant"):
        self.ledger, self.gate, self.desktop = ledger, gate or gates.Gate(), desktop
        self.calls, self.parts, self.adapters = {}, {}, {}
        for cls in ALL:
            name = cls.component
            if name in STAND_INS:
                self.parts[name] = STAND_INS[name][2]()
                transport = self._counted(name, self.parts[name])
            else:
                transport = _sealed(name)
            extra = {"people": people} if name == "buzz" else {}
            self.adapters[name] = cls(transport, self.gate, ledger, places, **extra)
        self.adapters["noca"].hover = self.adapters["buzz"].hover = self.adapters["hover"]
        for name, (replaces, why, _make) in STAND_INS.items():
            self._sign("declared", "%s | %s | %s" % (name, replaces, why))
        for thing, by in NOT_RUN_HERE.items():
            self._sign("not run here", "%s | %s" % (thing, by or "not used by this slice"))

    def _counted(self, name, inner):
        def send(req):
            self.calls[name] = self.calls.get(name, 0) + 1
            return inner(req)
        return send

    def _sign(self, act, obj):
        self.ledger.emit("admin.action", "aurora", self.desktop, data={"cat": "mock", "act": act, "obj": obj})

    def close(self):
        """Sign how often each stand-in was called. Run once, at the end of a run."""
        for name in STAND_INS:
            self._sign("used", "%s | %d" % (name, self.calls.get(name, 0)))

def report(ledger):
    """What was mocked, from the signed ledger only."""
    if not ledger.check():
        raise perm.Refused("the ledger does not verify, so its mock list cannot be trusted")
    out = {"mocked": {}, "not_run_here": {}}
    for e in ledger.events:
        d = e["data"]
        if e["type"] != "admin.action" or d["cat"] != "mock" or e["actor"] != "aurora":
            continue
        first, _, rest = d["obj"].partition(" | ")
        if d["act"] == "declared":
            replaces, _, why = rest.partition(" | ")
            out["mocked"][first] = {"replaces": replaces, "why": why, "calls": None}
        elif d["act"] == "used":
            out["mocked"][first]["calls"] = int(rest)
        elif d["act"] == "not run here":
            out["not_run_here"][first] = rest
    return out

def text(r):
    lines = ["MOCK %s: stands in for %s (%s). Calls: %s" %
             (n, m["replaces"], m["why"], "not closed" if m["calls"] is None else m["calls"])
             for n, m in r["mocked"].items()]
    for t, by in r["not_run_here"].items():
        if by in r["mocked"]:       # a stand-in that was never called covered nothing
            by = "stood in by " + by if r["mocked"][by]["calls"] else "%s stand-in not exercised" % by
        lines.append("NOT RUN HERE %s: %s" % (t, by))
    return "\n".join(lines)

@contextmanager
def fence():
    """While this holds, the engine process can open no connection and start no program, so no
    real component can be reached by accident. It does not cover the browser or C extensions."""
    def stop(*a, **k):
        raise perm.Refused("fence: a mocked run tried to reach something real")
    kept = (socket.socket.connect, socket.socket.connect_ex, subprocess.Popen.__init__, os.system, os.posix_spawn)
    socket.socket.connect = socket.socket.connect_ex = subprocess.Popen.__init__ = os.system = os.posix_spawn = stop
    try:
        yield
    finally:
        (socket.socket.connect, socket.socket.connect_ex, subprocess.Popen.__init__, os.system, os.posix_spawn) = kept
