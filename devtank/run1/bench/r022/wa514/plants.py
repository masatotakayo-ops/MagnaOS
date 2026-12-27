"""Each break is planted in a copy of master; it counts only if pytest ends with a failure."""
import os, shutil, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
TESTS = ["tests/test_second_person.py", "tests/test_adapters.py", "tests/test_verify_kill.py"]
P, C, G = "aurora_contracts/permissions.py", "aurora_slice/core.py", "aurora_contracts/gate.py"
PLANTS = {
    "rule always on": (P, "if second_person and effect", "if effect"),
    "rule never on": (P, "if second_person and effect", "if False and effect"),
    "contract default on": (P, "desktop, second_person=False):", "desktop, second_person=True):"),
    "gate ignores the setting": (G, 'item["desktop"], self.second_person()):', 'item["desktop"]):'),
    "slice does not hand it to the gate": (C, "gates.Gate(second_person=second_person)", "gates.Gate()"),
    "slice default on": (C, "holder=None, second_person=False):", "holder=None, second_person=True):"),
    "E0114 two lines removed": (C, 'if job.state == "verifying":     # died', 'if False:     # died'),
    "restore swallows the unread send": (C, "                    raise                # sent", "                    pass                # sent"),
}
caught = 0
for name, (path, old, new) in PLANTS.items():
    d = tempfile.mkdtemp()
    shutil.copytree(M, d, dirs_exist_ok=True)
    s = open(os.path.join(d, path)).read()
    assert s.count(old) == 1, (name, s.count(old))
    open(os.path.join(d, path), "w").write(s.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", *TESTS],
                       cwd=d, capture_output=True, text=True, timeout=200)
    hit = r.returncode == 1
    caught += hit
    print("%s  %s: %s" % ("CAUGHT" if hit else "MISSED", name, r.stdout.strip().splitlines()[-1]))
    shutil.rmtree(d)
print("%d of %d caught" % (caught, len(PLANTS)))
