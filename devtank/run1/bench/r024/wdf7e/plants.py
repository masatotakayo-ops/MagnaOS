# One break per guard on a throwaway copy, then the unbroken tree green. python3 -B plants.py
import os, shutil, subprocess, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
P = [("status is copied from the server", "aurora_slice/bridge.js", "} settle(s); })", "} })"),
     ("a server card is outside the demo timers", "aurora_slice/bridge.js", "det:undefined,sim:1,g:6,", "det:undefined,g:6,"),
     ("the page pulls on load", "aurora_slice/bridge.js", "if(!NAIVE){ pull(); setInterval(()=>{ if(!document.hidden) pull(); },4000); }", ""),
     ("fonts.css has no Inter 400", "aurora_slice/brand.py", "for w in (500, 600)", "for w in (400, 500, 600)"),
     ("unbroken", None, None, None)]
for name, f, old, new in P:
    d = tempfile.mkdtemp(); t = shutil.copytree(M, d + "/m")
    if f:
        s = open(t + "/" + f).read(); assert s.count(old) == 1, name
        open(t + "/" + f, "w").write(s.replace(old, new))
    test = "tests/test_web.py" if "brand" in (f or "") else "tests/test_cards.py"
    r = subprocess.run("timeout 120 python3 -B -m pytest -q -p no:cacheprovider %s" % test, shell=True, cwd=t, capture_output=True, text=True)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "no output"
    print(("green" if r.returncode == 0 else "RED  "), name, "|", last, flush=True)
    shutil.rmtree(d)
