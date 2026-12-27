"""Delete each guard of places.py in a copy; the unit tests must turn red. python3 -B plants.py"""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
PLANTS = [
 ("mail is per person", 'connector(data, p.id, name)', 'connector(data, "omar", name)'),
 ("others are only Busy", 'e["title"] if key == mine else "Busy"', 'e["title"]'),
 ("calendar desktop filter", ' or desktop not in got["desktops"]', ''),
 ("clash refused at booking", '        if any(start < e and s < end for s, e in spans):', '        if False:'),
 ("find skips busy", 'if not any(t < e and s < t + minutes * 60 for s, e in spans):', 'if True:'),
 ("unreadable calendar not free", '    if bad:\n        raise', '    if False:\n        raise'),
 ("booking passes the gate", '        app.gate.pass_through(p, "calendar.book"', '        (lambda *a: 0)(p, "calendar.book"'),
 ("booking is in the Ledger", '        app.ledger.emit("admin.action"', '        (lambda *a, **k: 0)("admin.action"'),
 ("listing hides outward links", '            real = safe_path(home, (rel + "/" if rel else "") + n)', '            real = os.path.join(full, n)'),
 ("listing path confined", 'full = safe_path(home, rel) if rel else', 'full = os.path.join(home, rel) if rel else'),
 ("project must exist, read", '    if out["project"] not in names:', '    if False:'),
 ("project must exist, save", '        if a["project"] not in av.call(p, "list_projects", desktop):', '        if False:'),
 ("bad shape named", 'except (KeyError, TypeError, ValueError):\n            rows', 'except ZeroDivisionError:\n            rows'),
]
red = 0
for name, old, new in PLANTS:
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(os.path.join(HERE, "master"), d + "/m", ignore=shutil.ignore_patterns("__pycache__"))
        p = d + "/m/aurora_slice/places.py"
        s = open(p).read()
        assert s.count(old) == 1, name
        open(p, "w").write(s.replace(old, new))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_places.py"],
                           cwd=d + "/m", capture_output=True, text=True, timeout=200)
        red += r.returncode == 1
        print(("RED  " if r.returncode == 1 else "GREEN") + "  " + name + "  (" + r.stdout.strip().splitlines()[-1] + ")")
print("%d of %d plants red" % (red, len(PLANTS)))
