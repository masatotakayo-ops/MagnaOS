"""Plant one break at a time in a copy; each must fail an assertion of tests/test_brand.py."""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
B = "aurora_slice/brand.py"
PLANTS = [
 ("page not branded", "aurora_slice/server.py", "return brand.brand(head", "return (head", "test_served_page or every_screen"),
 ("font lookup open to any name", B, "if name not in TYPES:\n        return None", "if not name:\n        return None\n    if name not in TYPES:\n        return b'x', 'text/plain'", "sign_in"),
 ("a missing fix is skipped", B, 'raise RuntimeError("brand: text to fix was not found: " + old)', "continue", "stops_the_server"),
 ("Inter 400 face allowed", B, "for w in (500, 600)", "for w in (400, 500, 600)", "every_screen"),
 ("weight rewrite dropped", B, "html = WEIGHT.sub(_clamp, html)", "pass", "test_served_page"),
 ("cyrillic faces removed", B, ',\n                          ("inter-cyrillic.woff2", CYR), ("inter-cyrillic-ext.woff2", CYREXT))', ")", "every_screen"),
 ("em dash in served copy", B, '("App, skills and harness", "App, skills, and harness"),', '("App, skills and harness", "App \\u2014 skills, and harness"),', "every_screen"),
 ("slash in served copy", B, '("Ambience, wind and world", "Ambience, wind, and world"),', '("Ambience, wind and world", "Ambience and wind/world"),', "every_screen"),
 ("comma fix removed", B, '    ("Skill, GEPA and loop", "Skill, GEPA, and loop"),\n', "", "every_screen"),
]
for name, path, old, new, k in [x for x in PLANTS if not sys.argv[1:] or x[0] in sys.argv[1:]]:
    d = tempfile.mkdtemp(); shutil.copytree(os.path.join(HERE, "master"), d, dirs_exist_ok=True)
    p = os.path.join(d, path); s = open(p).read(); assert s.count(old) == 1, (name, s.count(old))
    s = s.replace(old, new)
    if name == "cyrillic faces removed":
        s = s.replace("RANGES = (LATIN, EXT, CYR, CYREXT)", "RANGES = (LATIN, EXT)")
    open(p, "w").write(s)
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_brand.py", "-k", k], cwd=d, capture_output=True, text=True)
    why = [l for l in r.stdout.splitlines() if l.startswith("E ")][:1]
    print("CAUGHT" if r.returncode == 1 and ("assert" in r.stdout or "DID NOT RAISE" in r.stdout) else "MISSED", name, "|", (why or [r.stdout[-200:]])[0][:150], flush=True)
    shutil.rmtree(d)
