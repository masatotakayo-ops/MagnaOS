import sys,time,json,re,http.client,collections
routes,out=sys.argv[1:3]
def req(m,p,body=None,ct="application/json"):
    c=http.client.HTTPConnection("127.0.0.1",7100,timeout=8)
    try:
        c.request(m,p,body=body,headers={"Content-Type":ct} if body is not None else {})
        r=c.getresponse(); return r.status,dict((k.lower(),v) for k,v in r.getheaders()),r.read()
    finally: c.close()
for _ in range(100):
    try: req("GET","/api/openapi.json"); break
    except OSError: time.sleep(0.2)
# 1. census: an unknown method runs no handler. Declared path -> 405 + Allow; undeclared -> the Desktop page fallback.
census=[]
def concrete(p): return re.sub(r'\{\*?[a-z_]+\}','x1',p)
controls=[(p,req("PROBE",p)[0]) for p in ["/api/no-such-route","/agents/api/no-such-route","/api/projects/x1/no-such"]]
for line in open(routes):
    svc,p,meth,src=line.rstrip("\n").split("\t")
    st,h,b=req("PROBE",concrete(p))
    allow=",".join(sorted(x for x in h.get("allow","").split(",") if x and x!="HEAD"))
    census.append((svc,p,meth,allow,st,"present" if st==405 else "absent",src))
open(out+"/census.tsv","w").write("service\tpath\thead_methods\trelease_allow\tprobe_status\trelease\tsource\n"+"".join("\t".join(map(str,r))+"\n" for r in census))
# 2. real calls
log=[]
def call(m,p,body=None,ct="application/json"):
    if isinstance(body,dict): body=json.dumps(body)
    st,h,b=req(m,p,body,ct)
    log.append(f"$ {m} {p}"+(f"  body={body}" if body is not None else "")+f"\n  {st} {h.get('content-type','')} {len(b)} bytes\n  {b[:400].decode('utf-8','replace')}\n")
    return st,h,b
for p in ["/api/status","/api/setup","/api/settings/desktop","/api/projects","/api/events","/api/monitor","/api/updates","/api/usage","/api/agents","/api/accounts","/api/agents/budgets","/api/hosts","/api/openapi.json","/api/backups","/agents/api/routines","/agents/api/inbox"]:
    call("GET",p)
call("PUT","/api/settings/desktop",{"appearance":{"theme":"dark"}})
call("PUT","/api/settings/desktop",{"widgets":[1]})
merged=json.loads(call("GET","/api/settings/desktop")[2] or b"{}")
apps=json.loads(call("GET","/api/apps")[2])
roots_b=call("GET","/api/files/roots")[2]
roots=json.loads(roots_b)
rt="none"
for r in roots:
    rid=r.get("id") or r.get("name")
    if call("POST",f"/api/files/{rid}/mkdir?path=probe")[0]==204:
        call("PUT",f"/api/files/{rid}/write?path=probe/a.txt",{"content":"hello"})
        st,_,b=call("GET",f"/api/files/{rid}/read?path=probe/a.txt")
        call("GET",f"/api/files/{rid}/list?path=probe")
        rt=f"root {rid}: read back {st} {b[:40]!r}"
        break
call("POST","/api/projects",{"schema":1,"project":"demo","workspace":{"runtime":"incus"},"agents":["claude-code"],"capabilities":[]})
call("GET","/api/projects")
call("POST","/api/backups/snapshot")
call("GET","/api/projects/demo/mcp")
call("GET","/api/projects/demo/ptys")
oa=json.loads(req("GET","/api/openapi.json")[2])
open(out+"/openapi.json","w").write(json.dumps(oa))
open(out+"/calls.txt","w").write("\n".join(log))
c=collections.Counter((r[0],r[5]) for r in census)
s=["controls (PROBE on undeclared paths): "+" ".join(f"{p}={s}" for p,s in controls)]
for k in sorted(c): s.append(f"{k[0]} routes declared by HEAD source, {k[1]} in release: {c[k]}")
s.append("cloudd present with a different method set: %d"%sum(1 for r in census if r[0]=="cloudd" and r[5]=="present" and r[2]!=r[3]))
s.append("OpenAPI paths in release: %d"%len(oa.get("paths",{})))
s.append("apps listed: %d"%len(apps))
s.append("desktop settings keys after two PUTs: %s"%sorted(merged))
s.append("files round trip: "+rt)
open(out+"/summary.txt","w").write("\n".join(s)+"\n")
