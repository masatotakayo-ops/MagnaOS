# python3 unit_plants.py : each rule broken once in a copy; tests/test_setup.py must go red.
import os, shutil, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
P = [("code", "if not self.code or not isinstance(given, str) or not hmac.compare_digest(given.encode(), self.code.encode()):", "if False:"),
     ("done", 'if self.done:\n            return', 'if False:\n            return'),
     ("empty realm", 'if not self.record.get("started") and self.kc.has_users():', "if False:"),
     ("two desktops", "if len(named) < 2:", "if not named:"),
     ("password length", "len(password) < MIN_PASSWORD", "not password"),
     ("one owner", "if i and role not in ROLES:", "if False:"),
     ("unknown desktop", "if unknown:", "if False:"),
     ("model offered", "if model not in offered:", "if False:"),
     ("rollback", "self.kc.delete_user(uid)", "pass"),
     ("airgap", 'if plan["airgap"]:', "if False:"),
     ("persist", '"setup.record[%s]" % k', '"other.record[%s]" % k'),
     ("own desktops only", "for i, key in enumerate(mine):", 'for i, key in enumerate(sorted(run.record["desktops"])):')]
red = 0
for name, old, new in P:
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(M, t + "/m")
        f = t + "/m/aurora_slice/first_run.py"
        s = open(f).read()
        assert s.count(old) == 1, name
        open(f, "w").write(s.replace(old, new))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_setup.py"],
                           cwd=t + "/m", capture_output=True, text=True, timeout=200)
        red += r.returncode != 0
        print(name, "RED" if r.returncode else "GREEN", r.stdout.strip().splitlines()[-1])
print("unit plants red: %d of %d" % (red, len(P)))
