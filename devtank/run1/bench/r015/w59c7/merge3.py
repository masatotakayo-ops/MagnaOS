"""3-way merge of one r014 entry into master/. base = E0074 (r013/w50d3/master). usage: merge3.py <entry_master> [file...]"""
import filecmp, os, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "../../r013/w50d3/master")
X, O = sys.argv[1], os.path.join(H, "master")
skip = ("__pycache__", ".pytest_cache")
for d, ds, fs in os.walk(X):
    ds[:] = [x for x in ds if x not in skip]
    for f in fs:
        r = os.path.relpath(os.path.join(d, f), X); x, b, o = (os.path.join(p, r) for p in (X, B, O))
        if os.path.exists(b) and filecmp.cmp(b, x, False): continue
        if not os.path.exists(o): os.makedirs(os.path.dirname(o), exist_ok=True); shutil.copy(x, o); print("added   ", r); continue
        if filecmp.cmp(o, x, False): print("same    ", r); continue
        if not os.path.exists(b): print("BOTH-ADDED", r); continue
        if filecmp.cmp(o, b, False): shutil.copy(x, o); print("taken   ", r); continue
        p = subprocess.run(["git", "merge-file", "-p", "-L", "ours", "-L", "base", "-L", "theirs", o, b, x], capture_output=True, text=True)
        open(o + (".merged" if p.returncode else ""), "w").write(p.stdout); print("merged  " if not p.returncode else "CONFLICT", r, p.returncode or "")
