# python3 plants.py : break a copy of master four ways; the new test must fail, the old L3 test is run beside it.
import os, shutil, subprocess, sys, tempfile
HERE=os.path.dirname(os.path.abspath(__file__))
CSS=b"</style>"
def sub(rel, old, new):
    def f(root):
        p=os.path.join(root,rel); s=open(p).read(); assert old in s,(rel,old); open(p,"w").write(s.replace(old,new,1))
    return f
P=[("faint body text on the Decide card","japan-light",sub("aurora_slice/bridge.js",'<p style="white-space:pre-wrap">','<p style="white-space:pre-wrap;opacity:.15">')),
   ("glow hidden in Signature","signature-light",sub("aurora_slice/mockup.html","</style>","body.signature .chor-wedge{display:none}</style>")),
   ("white Approve on white, dark only","signature-dark",sub("aurora_slice/mockup.html","</style>","body.dark [data-slice-ok]{color:#fff!important;background:#fff!important}</style>")),
   ("theme command never typed","signature-dark",sub("aurora_slice/browser_check.js","['Theme: '+theme,'Sky: '+sky]","['Sky: '+sky]"))]
def t(root,*a):
    r=subprocess.run([sys.executable,"-B","-m","pytest","-q","-p","no:cacheprovider",*a],cwd=root,capture_output=True,text=True,timeout=200)
    return r.returncode, r.stdout.strip().splitlines()[-1]
for name,look,f in P:
    with tempfile.TemporaryDirectory() as d:
        c=os.path.join(d,"c"); shutil.copytree(os.path.join(HERE,"master"),c); f(c)
        new=t(c,"tests/test_l3_looks.py","-k",look)
        old=t(c,"tests/test_l3.py","-k","bell or order or hold_waits")
        print("%s: new %s [%s] | old %s [%s]"%(name,"CAUGHT" if new[0]==1 else "MISSED",new[1],"caught" if old[0] else "passes",old[1]),flush=True)
