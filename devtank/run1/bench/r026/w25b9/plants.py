"""python3 plants.py : break each fix made during this merge in a copy; its unit test must go red. No Docker."""
import os, shutil, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
PLANTS = [("uuid_name", "aurora_slice/first_run.py", 'return dataclasses.replace(p, id=name)', 'return p'),
          ("sample_person", "aurora_slice/desktops.py", 'r["role"] in roles)', 'False)'),
          ("agent_name", "aurora_slice/first_run.py", "if user in TAKEN:", "if False:"),
          ("short_name", "aurora_slice/first_run.py", "len(user) < 3 or ", "")]
for name, path, old, new in PLANTS:
    with tempfile.TemporaryDirectory() as t:
        d = os.path.join(t, "m")
        shutil.copytree(M, d, ignore=shutil.ignore_patterns("__pycache__"))
        src = open(os.path.join(d, path)).read()
        assert old in src, name
        open(os.path.join(d, path), "w").write(src.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_setup.py"],
                           cwd=d, capture_output=True, text=True, timeout=200)
        print(name, "RED" if r.returncode else "GREEN", r.stdout.strip().splitlines()[-1])
