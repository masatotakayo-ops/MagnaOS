"""Record what the real noca-agent prints at each pause; the suite's stand-in replays it."""
import json, sys
sys.path.insert(0, sys.argv[1])
from noca_standin import Worker
KEEP = ("task_id", "status", "plan", "final", "steps", "requests")
out = {}
for name, ask in (("calls", False), ("question", True)):
    w = Worker(steps=("a", "b"), ask=ask)
    c = lambda *a: json.loads(w({"argv": ["noca-agent", *a]}))
    c("run", "--task-id=t1", "--query=do", "--mode=sequential")
    shots = []
    while True:
        s = c("status", "--task-id=t1")
        s["data"] = {k: s["data"][k] for k in KEEP}
        shots.append(s)
        p = [r for r in s["data"]["requests"] if r["status"] == "pending"]
        if not p:
            break
        assert c("respond", "--task-id=t1", "--request-id=" + p[0]["id"], "--answer=v2" if ask else "--decision=approve")["ok"]
        assert c("resume", "--task-id=t1")["ok"]
    out[name] = shots
    w.close()
json.dump(out, open(sys.argv[2], "w"), indent=1, sort_keys=True)
print({k: [s["data"]["status"] for s in v] for k, v in out.items()})
