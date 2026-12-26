"""Plant one break at a time in server.py on a copy; the gate test must fail for each."""
import os, shutil, subprocess, sys, tempfile
BREAKS = [
    ('if scheme != "Bearer" or verify is None:', 'if verify is None:'),
    ('if p.kind != "person":', 'if False:'),
    ('perm.check(p, ROUTES[method, path], DESKTOP, data_class=LABEL)', 'pass'),
    ('ROUTES[method, path], DESKTOP, data_class=LABEL', '"read", DESKTOP, data_class=LABEL'),
    ('DESKTOP, data_class=LABEL)', 'DESKTOP)'),
    ('DESKTOP, data_class=LABEL)', '(list(p.desktops) or [DESKTOP])[0], data_class=LABEL)'),
    ('            if not self._enter("GET", u.path):\n                return\n', ''),
    ('            if not p:\n                return\n', '            p = p or perm.Principal("x", "Owner")\n'),
    ('def make(port=0, mockup=None, verify=None):\n', 'def make(port=0, mockup=None, verify=None):\n    verify = verify or __import__("aurora_slice.mockrealm").mockrealm.verify\n'),
    ('app.ask(a["text"], p)', 'app.ask(a["text"], perm.Principal("olga", "Owner", clearance="restricted"))'),
    ('app.decide(a["id"], a["decision"], p)', 'app.decide(a["id"], a["decision"], perm.Principal("olga", "Owner", clearance="restricted"))'),
    ('("GET", "/state"): "read"', '("GET", "/state"): "send"'),
]
src = sys.argv[1]; caught = 0
for i, (old, new) in enumerate(BREAKS, 1):
    d = tempfile.mkdtemp()
    shutil.copytree(src, d, dirs_exist_ok=True)
    p = os.path.join(d, "aurora_slice", "server.py"); s = open(p).read()
    assert s.count(old) == 1, old
    open(p, "w").write(s.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_front_gate.py"], cwd=d, capture_output=True, text=True, timeout=120)
    caught += r.returncode != 0
    print(i, "caught" if r.returncode else "SURVIVED", repr(old[:50]), "->", repr(new[:50]))
    shutil.rmtree(d)
print("%d of %d planted breaks caught" % (caught, len(BREAKS)))
sys.exit(caught != len(BREAKS))
