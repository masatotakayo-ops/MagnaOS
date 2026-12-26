"""Six planted faults, each in a throw-away copy of master/: tests/test_desktops.py must fail for each.
python3 plants.py   (no Docker, about 20 s)"""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
D, C = "aurora_slice/desktops.py", "aurora_slice/core.py"
PLANTS = {
    "a realm group may use a personal key": (D, "return name == MINE or name.startswith(OWN)", "return name == MINE"),
    "hyphens allowed in desktop names": (D, 'r"[a-z0-9][a-z0-9_]{0,39}"', 'r"[a-z0-9][a-z0-9_-]{0,39}"'),
    "a Viewer gets a personal desktop": (D, 'p.role not in ("Owner", "Admin", "Member")', 'p.role == "Guest"'),
    "the person is not admin of their own desktop": (D, "admin_of=p.admin_of | {own})", "admin_of=p.admin_of)"),
    "relay gone counts only as ConnectionError": (C, 'except OSError:                  # nothing was sent', 'except ConnectionError:    # nothing was sent'),
    "send snapshot not kept with the job": (C, 'self.plan[job.id].setdefault("before", [e["id"] for e in seen])', '[e["id"] for e in seen]'),
}
caught = 0
for name, (path, a, b) in [("clean", (D, "", ""))] + list(PLANTS.items()):
    with tempfile.TemporaryDirectory() as t:
        m = os.path.join(t, "m")
        shutil.copytree(os.path.join(HERE, "master"), m, ignore=shutil.ignore_patterns("__pycache__"))
        if a:
            s = open(os.path.join(m, path)).read()
            assert s.count(a) == 1, (name, s.count(a))
            open(os.path.join(m, path), "w").write(s.replace(a, b))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_desktops.py"],
                           cwd=m, capture_output=True, text=True, timeout=120)
        print("%-48s %s" % (name, r.stdout.strip().splitlines()[-1]))
        caught += bool(a) and r.returncode != 0
print("caught %d of %d" % (caught, len(PLANTS)))
