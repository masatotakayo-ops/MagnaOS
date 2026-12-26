"""l1probe: can this aurora_contracts package carry the L1 story and leave an honest Ledger (L2)?
Usage: python3 l1probe.py <dir holding aurora_contracts/ and tests/noca_recorded.json>
NOCA is a MOCK here: it replays the recorded replies. One line per rule: PASS or GAP. Exit 1 on any GAP."""
import glob, json, os, re, sys
ROOT = os.path.abspath(sys.argv[1]); sys.path.insert(0, ROOT); sys.dont_write_bytecode = True
from aurora_contracts import events, gate, job as J, permissions as perm
from aurora_contracts.adapters.noca import Noca, NocaBridge
from aurora_contracts.adapters.buzz import Buzz

REC = json.load(open(os.path.join(ROOT, "tests", "noca_recorded.json")))
TO_STATE = {"job.created": "queued", "worker.started": "running", "worker.held": "held",
            "worker.released": "running", "worker.done": "verifying", "verify.pass": "done",
            "verify.fail": "replan", "job.cancelled": "cancelled", "job.failed": "failed"}
results, silent, wrong = [], [], []

def rule(name, ok, detail):
    results.append(ok); print("%-4s %-22s %s" % ("PASS" if ok else "GAP", name, detail))

def snap(j):
    return (j.state, j.result, j.held_effect, len(j.evidence), tuple(s.verified for s in j.steps), len(j.steps))

def replay(led, jid):
    st = None
    for e in led.events:
        if e["job"] == jid: st = TO_STATE.get(e["type"], st)
    return st

def watched(verb, fn):
    def run(self, *a, **k):
        before, n = snap(self), len(self.ledger.events)
        out = fn(self, *a, **k)
        if snap(self) != before and len(self.ledger.events) == n: silent.append(verb)
        if replay(self.ledger, self.id) != self.state:
            wrong.append("after %s job is %s, Ledger replays %s" % (verb, self.state, replay(self.ledger, self.id)))
        return out
    return run
for verb in "start step hold suspend unsuspend release retry submit check cancel give_up".split():
    setattr(J.Job, verb, watched(verb, getattr(J.Job, verb)))

def ledger(): return events.Ledger(*events.hmac_keys())
def newjob(led, owner): return J.Job("t1", owner.id, "plant", "p", ("nora",), ("noca",), 1.0, 10, ledger=led)
owner = perm.Principal("olga", "Owner", clearance="restricted")

class Worker:                       # MOCK NOCA
    def __init__(self, replies): self.replies = [dict(c) for c in replies]
    def __call__(self, req):
        op = req["argv"][1]
        i = next(i for i, c in enumerate(self.replies) if c["op"] == op)
        return self.replies.pop(i)["out"]

# 1. the story: worker runs, effect held, a person approves, checker passes, done
led, g = ledger(), gate.Gate()
ad = Noca(Worker(REC["approve"][1:]), g, led)
job = newjob(led, owner); bridge = NocaBridge(ad, job, owner, "nora")
try:
    item = bridge.pull()[0]; held = job.state
    bridge.decide(item["id"], owner, decision="approve"); claimed = job.state
    job.check("checker", True, ["report.txt"])
    rule("story", (held, claimed, job.state) == ("held", "verifying", "done") and led.check(),
         "held=%s after-approval=%s end=%s (mock NOCA)" % (held, claimed, job.state))
except Exception as e:
    rule("story", False, repr(e))

# 2. a failed check and a replan, to cover verify.fail
j2 = newjob(ledger(), owner)
j2.start("nora"); j2.step("nora", "a", 1); j2.submit("nora", "r"); j2.check("checker", False, ["bad"])
j2.retry(owner); j2.submit("nora", "r2"); j2.check("checker", True, ["good"])

for verb in ('cancel', 'give_up'):
    j = newjob(ledger(), owner); j.start('nora'); getattr(j, verb)('olga')

# 3. a paused worker that then asks for approval changes what the hold is waiting for
led = ledger(); bridge = NocaBridge(Noca(Worker([]), gate.Gate(), led), newjob(led, owner), owner, "nora")
bridge.job.start("nora"); bridge.job.suspend("nora", "the worker is paused")
n, before = len(led.events), bridge.job.held_effect
bridge._raise({"id": "r1", "payload": {"question": "Approve?", "approvals": [{"tool": "t", "args": {}}]}})
if bridge.job.held_effect != before and not any(e["type"] in ("worker.held", "decision.needed") for e in led.events[n:]):
    silent.append("pause-to-approval")

rule("L2-replay", not wrong, "; ".join(sorted(set(wrong))) or "Ledger events give the job state after every move")
rule("L2-silent-change", not silent, "unrecorded: %s" % sorted(set(silent)) if silent else "every job change wrote an event")

# 4. Ask: something besides job.py must turn a request into a Job
makers = [os.path.basename(f) for f in glob.glob(os.path.join(ROOT, "aurora_contracts", "**", "*.py"), recursive=True)
          if re.search(r"(?<![\w.])(?:\w+\.)?Job\(", open(f).read()) and not f.endswith("job.py")]
rule("L1-ask-makes-job", bool(makers), "made by %s" % makers if makers else "nothing in the package creates a Job from a request")

# 5. starting the worker: a hold must reach Decide as an event
led, g = ledger(), gate.Gate()
ad = Noca(Worker([]), g, led)
try:
    ad.call(owner, "run", "plant", {"task_id": "t1", "query": "count brackets", "mode": "sequential"}); h = None
except gate.Held as x:
    h = x.item
told = any(e["type"] == "decision.needed" for e in led.events)
rule("L1-run-hold-shown", h is None or told,
     "run not held" if h is None else "run held as %s, decision.needed %s" % (h["id"], "emitted" if told else "NOT emitted"))

# 6. a send held at the gate, then approved: needed and done must both be recorded
led, g, sent = ledger(), gate.Gate(), []
bz = Buzz(lambda r: sent.append(r) or {}, g, led, places={"ops": perm.Place("plant", "open")})
args = {"channel": "ops", "text": "brackets short by 40"}
try:
    bz.call(owner, "post", "plant", args)
    rule("L1-send-held", False, "a send went through unheld")
except gate.Held as x:
    bz.call(owner, "post", "plant", args, approval=g.approve(x.item["id"], owner))
    names = [e["type"] for e in led.events]
    rule("L1-send-held", "decision.needed" in names and "decision.done" in names and len(sent) == 1,
         "sent=%d after approval, Ledger holds only %s" % (len(sent), names))

# 7. a call that fails must not read as done in the Ledger
led = ledger()
def down(req): raise OSError("component down")
g = gate.Gate(); bz = Buzz(down, g, led, places={"ops": perm.Place("plant", "open")})
try:
    try: bz.call(owner, "post", "plant", args)
    except gate.Held as x: bz.call(owner, "post", "plant", args, approval=g.approve(x.item["id"], owner))
except OSError: pass
acts = [e for e in led.events if e["type"] == "admin.action"]
marked = any("fail" in json.dumps(e["data"]).lower() for e in led.events)
rule("L2-failed-call", not acts or marked, "transport failed; %d admin.action for it, failure %s" % (len(acts), "recorded" if marked else "NOT recorded"))

# 8. who may close a job
for name, who, ev in (("blank-checker", "", ["x"]), ("engine-as-checker", "noca", ["x"]), ("blank-evidence", "checker", [""]), ("agent-as-checker", "nora", ["x"])):
    j = newjob(ledger(), owner); j.start("nora"); j.submit("nora", "r")
    try: j.check(who, True, ev)
    except (J.BadMove, events.BadEvent): pass
    rule("check-" + name, j.state != "done", "refused" if j.state != "done" else "job closed as done")

# 9. L2 asks for a verify command over a stored chain
cmd = [f for f in glob.glob(os.path.join(ROOT, "aurora_*", "**", "*.py"), recursive=True) if "__main__" in open(f).read()]
rule("L2-verify-command", bool(cmd), "%s" % [os.path.basename(f) for f in cmd] if cmd else "no command and no stored Ledger to verify")
print("%d of %d rules pass" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
