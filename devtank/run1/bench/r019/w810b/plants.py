"""Plant each break in a copy of aurora_slice/desktops.py and count the tests of test_desktops.py that fail."""
import os, shutil, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
PLANTS = {
    "anyone opens a personal desktop": ('        if desktop != personal(p):\n', '        if False:\n'),
    "a realm group may name a personal desktop": ("return sorted(d for d in p.desktops | p.admin_of if NAME.fullmatch(d))",
                                                  "return sorted(p.desktops | p.admin_of)"),
    "claim keeps personal names": ("lambda names: frozenset(n for n in names if NAME.fullmatch(n))", "lambda names: names"),
    "owner may invent a desktop": ('                if desktop not in listed(p):\n', '                if False:\n'),
    "personal person is not admin": ("admin_of=frozenset({desktop}))\n    if not NAME", "admin_of=frozenset())\n    if not NAME"),
    "no recovery at start": ("            self._load(d)\n", "            pass\n"),
    "story mark changes": ('if k != "setup_by"}', '}'),
}
for name, (old, new) in PLANTS.items():
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(os.path.join(HERE, "master"), t, dirs_exist_ok=True)
        f = os.path.join(t, "aurora_slice", "desktops.py")
        s = open(f).read()
        assert s.count(old) == 1, name
        open(f, "w").write(s.replace(old, new))
        r = subprocess.run(["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_desktops.py"],
                           cwd=t, capture_output=True, text=True, timeout=200)
        print("%-45s %s" % (name, r.stdout.strip().splitlines()[-1]))
