"""Real NOCA CLI and store (model and desktop services stand in): pause a held worker at the NOCA
command line, then answer it in AURORA.  usage: $NOCA_PY -B live_pause.py MASTER"""
import json, sys
sys.path[:0] = [sys.argv[1], sys.argv[1] + "/tools"]
from noca_standin import Worker
from aurora_contracts import events, permissions as perm
from aurora_contracts.adapters import Noca
from aurora_contracts.gate import Gate
from aurora_contracts.job import Job
led = events.Ledger(*events.hmac_keys()); owner = perm.Principal("olga", "Owner", clearance="restricted")
w = Worker(steps=("a",)); ad = Noca(w, Gate(), led)
cli = lambda *a: json.loads(w({"argv": ["noca-agent", *a]}))
cli("run", "--task-id=t1", "--query=do", "--mode=sequential")
job = Job("t1", "olga", "plant", "p", ("bot",), ("noca",), 1, 99, ledger=led)
ad.follow("t1", job, owner); ad.poll("t1")
print("held:", job.state, "items:", len(ad.gate.pending))
r = cli("pause", "--task-id=t1"); print("pause at NOCA:", r["ok"], (r.get("data") or r.get("error")).get("status"))
st = ad.poll("t1"); print("poll:", st, "job:", job.state, "items:", len(ad.gate.pending))
item, = [i for i in ad.open] or list(ad.stalled.values())
try:
    ad.decide(item, owner, "approve"); st = ad.poll("t1")
    for i in list(ad.stalled.values()): ad.decide(i, owner, "approve"); st = ad.poll("t1")
    print("after approve:", st, "job:", job.state, "commands run:", w.calls.count("/command/execute"))
except Exception as e:
    print("approve failed:", type(e).__name__, e, "job:", job.state)
w.close()
# second worker: answered at the NOCA command line, then paused there
led = events.Ledger(*events.hmac_keys()); w = Worker(steps=("a",)); ad = Noca(w, Gate(), led)
cli = lambda *a: json.loads(w({"argv": ["noca-agent", *a]}))
cli("run", "--task-id=t2", "--query=do", "--mode=sequential")
job = Job("t2", "olga", "plant", "p", ("bot",), ("noca",), 1, 99, ledger=led)
ad.follow("t2", job, owner); ad.poll("t2")
rid = cli("status", "--task-id=t2")["data"]["requests"][0]["id"]
cli("respond", "--task-id=t2", "--request-id=" + rid, "--decision=approve"); cli("pause", "--task-id=t2")
print("outside: poll:", ad.poll("t2"), "job:", job.state, "items:", len(ad.gate.pending))
for i in list(ad.stalled.values()):
    ad.decide(i, owner, "approve")
    print("outside: after approve:", ad.poll("t2"), "job:", job.state, "commands run:", w.calls.count("/command/execute"))
w.close()
