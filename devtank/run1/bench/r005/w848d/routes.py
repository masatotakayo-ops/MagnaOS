# every route the cloned HEAD declares: service, path, methods, source line
import re,sys
src=sys.argv[1]
for svc,f,prefix in [("cloudd","cloudd/src/api.rs","/api"),("agents","agents/src/main.rs","")]:
    for n,line in enumerate(open(f"{src}/{f}",encoding="utf-8"),1):
        for m in re.finditer(r'\.route\(\s*"([^"]+)"\s*,(.*)',line):
            path,rest=m.groups()
            meth=sorted({x.upper() for x in re.findall(r'\b(get|post|put|patch|delete)\(',rest)})
            p=prefix+path
            if svc=="agents" and not p.startswith("/agents"): p="/agents"+p
            print(svc,p,",".join(meth),f"{f}:{n}",sep="\t")
