"""Find state changes that leave no Ledger entry. Reuse in any slice:

  w = Watch(ledger, snapshot)      # snapshot() -> JSON-able dict of every piece of state
  w.step("name", lambda: ...)      # flags the step if state changed and no entry was written
  w.unrecorded({"label": text})    # flags values that appear in no entry

Run as a script it drives one manufacturing job on the E0056 contracts with a mock NOCA."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aurora_contracts import events, gate as G, job as J, permissions as perm
from aurora_contracts.adapters.noca import Noca, NocaBridge

class Watch:
    def __init__(self, ledger, snapshot):
        self.ledger, self.snapshot, self.silent, self.steps = ledger, snapshot, [], 0
    def step(self, name, fn):
        before, n = json.loads(json.dumps(self.snapshot(), default=sorted)), len(self.ledger.events)
        out = fn()
        after = json.loads(json.dumps(self.snapshot(), default=sorted))
        changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
        new = [e["type"] for e in self.ledger.events[n:]]
        self.steps += 1
        if changed and not new:
            self.silent.append((name, changed))
        print("%-34s changed=%s entries=%s" % (name, changed, new))
        return out
    def unrecorded(self, values):
        text = json.dumps([e["data"] for e in self.ledger.events])
        return sorted(k for k, v in values.items() if str(v) not in text)

def story():
    """One job, held by the worker, approved, verified. Returns the watch, ledger, and job."""
    led, gate = events.Ledger(*events.hmac_keys()), G.Gate()
    plant = frozenset({"plant"})
    owner = perm.Principal("olga", "Owner", desktops=plant)
    state = {"status": "running", "requests": [], "final": None}
    log = [{"seq": 1, "kind": "progress", "data": {"plan": {"steps": [{"id": "s1", "description": "Draft the supplier mail"}]}, "started_steps": ["s1"]}}]
    ask = {"id": "r1", "kind": "input", "status": "pending",
           "payload": {"question": "Send the order?", "approvals": [{"tool": "send_mail", "args": {"to": "supplier"}}]}}
    def noca(req):
        op = req["argv"][1]
        after = next((int(a.split("=")[1]) for a in req["argv"] if a.startswith("--after=")), 0)
        if op == "events":
            return {"ok": True, "data": {"events": [e for e in log if e["seq"] > after]}}
        if op == "respond":
            state["requests"][0]["status"] = "resolved"
        if op == "resume":
            state.update(status="succeeded", final={"conclusion": "Order 4411 sent to the supplier"})
        return {"ok": True, "data": json.loads(json.dumps(state))}
    adapter = Noca(noca, gate, led)
    box = {}
    snap = lambda: dict(
        {"job." + k: v for k, v in (vars(box["job"]) if "job" in box else {}).items() if k != "ledger"},
        **{"job.steps": [vars(s) for s in box["job"].steps] if "job" in box else [],
           "gate.pending": sorted(gate.pending), "gate.approved": sorted(gate._approved)})
    w = Watch(led, snap)
    def make():
        box["job"] = J.Job("J1", "olga", "plant", "line-2", ("nora",), ("noca",), 5.0, 50, ledger=led)
    w.step("create job", make)
    job = box["job"]
    bridge = NocaBridge(adapter, job, owner, "nora")
    w.step("worker step", bridge.pull)
    w.step("spend 0.40", lambda: job.spend(0.4))
    state.update(status="waiting", requests=[ask])
    items = w.step("worker asks, job held", bridge.pull)
    w.step("approve and resume", lambda: bridge.decide(items[0]["id"], owner, decision="approve"))
    w.step("checker passes with evidence", lambda: job.check("checker", True, ["mail id MSG-9001 in sent folder"], (0,)))
    return w, led, job

def extra_cases():
    """Single calls the story does not reach."""
    out = []
    led, gate = events.Ledger(*events.hmac_keys()), G.Gate()
    owner = perm.Principal("olga", "Owner", desktops=frozenset({"plant"}))
    w = Watch(led, lambda: {"gate.pending": sorted(gate.pending), "gate.approved": sorted(gate._approved)})
    def hold():
        try:
            gate.pass_through(owner, "mail.send", {"to": "x"}, "send", "plant")
        except G.Held as h:
            return h.item["id"]
    i = w.step("gate holds a send", hold)
    w.step("gate approval", lambda: gate.approve(i, owner))
    sent = []
    def down(req):
        raise ConnectionError("worker is down")
    ad = Noca(down, G.Gate(), led)
    n = len(led.events)
    try:
        ad.call(owner, "stop", "plant", {"task_id": "J2"})
    except ConnectionError:
        pass
    false_entry = [e["type"] for e in led.events[n:]]
    return w, false_entry

if __name__ == "__main__":
    w, led, job = story()
    print("job state:", job.state)
    x, false_entry = extra_cases()
    print("silent state changes: story %d of %d steps, gate %d of %d steps" % (len(w.silent), w.steps, len(x.silent), x.steps))
    for name, keys in w.silent + x.silent:
        print("  silent:", name, keys)
    missing = w.unrecorded({"result": job.result, "evidence": job.evidence[0]})
    print("values in no entry:", missing)
    # a change inside a step that did write entries still counts if the entry does not say it
    replay = [e["type"] for e in led.events]
    print("entry between worker.released and verify.pass that says the job was submitted:",
          [t for t in replay[replay.index("worker.released")+1:replay.index("verify.pass")] if t != "admin.action"])
    print("entries with time 0.0: %d of %d" % (sum(e["ts"] == 0.0 for e in led.events), len(led.events)))
    print("entries written for a call that failed:", false_entry)
    if len(sys.argv) > 1:
        open(os.path.join(sys.argv[1], "story.jsonl"), "w").write("".join(json.dumps(e) + "\n" for e in led.events))
        open(os.path.join(sys.argv[1], "story.head"), "w").write(led.head())
