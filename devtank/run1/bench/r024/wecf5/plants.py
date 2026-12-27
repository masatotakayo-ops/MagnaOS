# Planted breaks in bridge.js: each must turn a test of tests/test_screens.py red. python3 -B plants.py
import os,shutil,subprocess,sys,tempfile
W=os.path.dirname(os.path.abspath(__file__))
PLANTS={"sample jobs stay":[("empty(WORK); ",""),("WORK.splice(0,WORK.length,","WORK.splice(0,0,")],
 "sample decisions stay":[("empty(st.pending); ",""),("st.pending.splice(0,st.pending.length,","st.pending.splice(0,0,")],
 "page can write a job state":("set(){}});","set(v){ Object.defineProperty(o,k,{get:()=>v,set(){}}); }, configurable:true});"),
 "no load on open":(" pull(); setInterval("," setInterval("),
 "sidebar sample count":('.au-n{display:none}','.au-n{}'),
 "ledger screen left as mockup":("Object.assign(APPS.ledger,","void Object.assign({},")}
for name,v in PLANTS.items():
    v=v if isinstance(v,list) else [v]
    t=tempfile.mkdtemp(); shutil.copytree(W+"/master",t+"/m"); p=t+"/m/aurora_slice/bridge.js"; s=open(p).read()
    for a,b in v:
        assert a in s,name; s=s.replace(a,b)
    if name=="no load on open": s=s.replace("if(!document.hidden) pull(); },3000)","},3000)")
    open(p,"w").write(s)
    r=subprocess.run([sys.executable,"-B","-m","pytest","-q","-p","no:cacheprovider","tests/test_screens.py"],cwd=t+"/m",capture_output=True,text=True,timeout=200)
    print("RED " if r.returncode else "STILL GREEN ",name,"|",r.stdout.strip().splitlines()[-1],flush=True); shutil.rmtree(t)
