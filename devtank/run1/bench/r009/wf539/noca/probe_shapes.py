import json
from standin import Worker
w=Worker(steps=("a","b"))
def c(*a): 
    out=w({"argv":["noca-agent",*a]}); print(a[0], out[:2500]); return json.loads(out)
r=c("run","--task-id=t1","--query=do","--mode=parallel")
s=c("status","--task-id=t1")
e=c("events","--task-id=t1","--after=0")
reqs=[x for x in s["data"]["requests"]]
c("respond","--task-id=t1","--request-id="+reqs[0]["id"],"--decision=approve")
print("calls after respond only:",w.calls)
c("status","--task-id=t1")
if len(reqs)>1:
    c("resume","--task-id=t1")
    print("calls after first resume:",w.calls)
    c("status","--task-id=t1")
    c("respond","--task-id=t1","--request-id="+reqs[1]["id"],"--decision=deny")
c("resume","--task-id=t1")
print("calls:",w.calls)
c("status","--task-id=t1")
w.close()
