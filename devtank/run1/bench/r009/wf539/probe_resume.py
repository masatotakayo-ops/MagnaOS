"""Against ANY master: approve a real NOCA worker through that master's Noca adapter and count what runs.
usage: NOCA_PY=... NOCA_SRC=... $NOCA_PY -B probe_resume.py MASTER STANDIN_DIR"""
import json, sys
sys.path[:0] = [sys.argv[1], sys.argv[2]]
from noca_standin import Worker
from aurora_contracts import events, permissions as perm
from aurora_contracts.adapters import Noca
from aurora_contracts.gate import Gate, Held
ledger = events.Ledger(*events.hmac_keys())
owner = perm.Principal("olga", "Owner", clearance="restricted")
w = Worker(steps=("a",))
w({"argv": ["noca-agent", "run", "--task-id=t1", "--query=do", "--mode=sequential"]})
ad = Noca(w, Gate(), ledger)
status = lambda: json.loads(w({"argv": ["noca-agent", "status", "--task-id=t1"]}))["data"]
args = {"task_id": "t1", "request_id": status()["requests"][0]["id"], "decision": "approve"}
try:
    ad.call(owner, "respond", "plant", args)
except Held as h:
    ad.call(owner, "respond", "plant", args, approval=ad.gate.approve(h.item["id"], owner))
print("task status after approve:", status()["status"])
print("commands run by the worker:", w.calls.count("/command/execute"))
print("events AURORA got:", [e["type"] for e in ledger.events])
print("adapter reads worker state:", hasattr(ad, "poll"))
w.close()
