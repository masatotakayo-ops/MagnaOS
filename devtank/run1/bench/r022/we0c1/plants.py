"""python3 -B plants.py: each break of this round's lines, in a copy of master, must make its test fail."""
import os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
C, P, K, S = "aurora_slice/core.py", "aurora_contracts/permissions.py", "test_verify_kill.py", "test_second_person.py"
BREAKS = [
    ("E0114 two lines removed", C, 'if job.state == "verifying":     # died', 'if False:     # died', K),
    ("start-up swallows the error", C, "if i in self.doing:      # not held again", "if False:      # not held again", K),
    ("setting on by default", P, 'or "off"\n', 'or "on"\n', S),
    ("setting ignored, always on", P, "and second_person():", ":", S),
    ("setting ignored, always off", P, "and second_person():", "and False:", S),
    ("a wrong word is a silent off", P, 'if value not in ("on", "off"):', 'if False:', S)]
caught = 0
for name, f, old, new, test in BREAKS:
    d = tempfile.mkdtemp(); shutil.copytree(os.path.join(HERE, "master"), d, dirs_exist_ok=True)
    s = open(os.path.join(d, f)).read(); assert s.count(old) == 1, name
    open(os.path.join(d, f), "w").write(s.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/" + test], cwd=d, capture_output=True, text=True, timeout=100)
    last = r.stdout.strip().splitlines()[-1]; ok = r.returncode == 1 and bool(re.search(r"\d+ failed", last)); caught += ok
    print("%-30s %s  %s" % (name, "CAUGHT" if ok else "MISSED", last)); shutil.rmtree(d)
print("%d of %d caught" % (caught, len(BREAKS)))
