"""Break one thing in a copy of master; the new test and the old suite are each run against it."""
import os, re, shutil, subprocess, sys
H=os.path.dirname(os.path.abspath(__file__))
def sub(f,a,b):
    def go(d):
        p=os.path.join(d,f); t=open(p).read(); n=re.sub(a,b,t,count=1,flags=re.M|re.S); assert n!=t,(f,a); open(p,"w").write(n)
    return go
G="tools/designs.py"   # break the SOURCE, rebuild with tools/gen.py, so the reproduction test cannot do the work
P={"service left out":sub(G,r'^d\("evolve",',"_skip=lambda *a: None\n_skip(\"evolve\","),
 "Data text empty":sub(G,r'"Capability card per app[^"]*"','""'),
 "one failure only":sub(G,r'\[\("Pause happens before tool calls.*?\)\],\n','[("Pause","draft")],\n'),
 "cost missing":sub(G,r'- Build: about \{s\[\'loc\'\]\} lines','- Build: unknown'),
 "stale line numbers":sub(G,r'n\.lineno\)\)\n            else','n.lineno+1))\n            else'),
 "wrong effect in op table":sub(G,r'%\(o\.name,o\.effect,','%(o.name,"read",'),
 "template placeholder left":sub(G,r'one workspace\n','[e.g., 10k users]\n'),
 "feature orphaned":sub(G,r'"passwords","",','"ledger","",'),
 "phrase not in architecture":sub(G,r'"### Admin center"','"### Billing center"'),
 "test plan loses rows":sub(G,r'enumerate\(s\["fails"\],1\)\)\n    status','enumerate(s["fails"][:-1],1))\n    status')}
def run(d,*t):
    return subprocess.run([sys.executable,"-B","-m","pytest","-q","-x","-p","no:cacheprovider",*t],cwd=d,capture_output=True,timeout=100).returncode
OLD=["tests/test_specs.py","tests/test_adapters.py","tests/test_drift.py"]
new=old=0
for name,go in P.items():
    d=os.path.join(H,"plant"); shutil.rmtree(d,ignore_errors=True); shutil.copytree(H+"/master",d); go(d)
    shutil.rmtree(d+"/specs/evolve",ignore_errors=True)
    subprocess.run([sys.executable,"-B","tools/gen.py"],cwd=d,check=True,capture_output=True)
    a=run(d,"tests/test_designs.py")==1; b=run(d,*OLD)!=0; new+=a; old+=b
    print("%-36s new test %s, old suite %s"%(name,"caught" if a else "MISSED","caught" if b else "missed"))
    shutil.rmtree(d)
print("new test caught %d of %d; old suite caught %d of %d"%(new,len(P),old,len(P)))
