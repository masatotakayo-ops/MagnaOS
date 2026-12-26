import json, sys
from standin import Worker
for decision, ask in (("approve", False), ("deny", False), ("answer", True)):
    w=Worker(steps=("a","b"), ask=ask)
    c=lambda *a: json.loads(w({"argv":["noca-agent",*a]}))
    c("run","--task-id=t1","--query=do","--mode=sequential")
    print("==", decision)
    for i in range(5):
        s=c("status","--task-id=t1")["data"]
        print("status", s["status"], [(r["status"], [x["args"].get("shell_command") for x in r["payload"].get("approvals",[])], r["payload"]["question"][:30]) for r in s["requests"]], s["steps"], "calls", [x for x in w.calls if x.startswith("echo") or x.startswith("/command")], (s["final"] or {}).get("conclusion"))
        p=[r for r in s["requests"] if r["status"]=="pending"]
        if not p: break
        r=c("respond","--task-id=t1","--request-id="+p[0]["id"], "--answer=v2" if ask else "--decision="+decision); assert r["ok"], r
        r=c("resume","--task-id=t1"); print("resume ok", r["ok"], r.get("error"))
    ev=c("events","--task-id=t1","--after=0","--limit=1000")["data"]["events"]
    print(len(ev), "events; kinds:", {k: sum(e["kind"]==k for e in ev) for k in sorted({e["kind"] for e in ev})})
    print("progress:", [(e["data"]["status"], e["data"]["reason"], e["data"]["steps"], e["data"].get("started_steps")) for e in ev if e["kind"]=="progress"][:14])
    print("in first page of 100:", len(c("events","--task-id=t1","--after=0")["data"]["events"]))
    w.close()
