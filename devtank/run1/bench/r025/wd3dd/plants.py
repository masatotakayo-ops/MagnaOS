"""python3 -B plants.py: break one merged line at a time in a copy of master; its test must go red. No Docker."""
import os, shutil, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
PLANTS = [
 ("wizard model not written as the setting", "aurora_slice/first_run.py", 'self.top.settings.set("sys.model", owner, plan["model"], src="settings")', "pass", "test_setup.py"),
 ("setting read once, not at use", "aurora_slice/model.py", "name or chosen() or", "name or", "test_settings_api.py"),
 ("admin lock restored under the wrong key", "aurora_slice/workspace.py", 'self.settings.locks = table(state, "settings.locks") if "settings.locks" in state else self.settings.locks', 'self.settings.locks.update({tuple(k.split("|")): v for k, v in table(state, "settings.locks").items()})', "test_locks.py"),
 ("setup runs without the code", "aurora_slice/first_run.py", "if not self.code or not isinstance(given, str) or not hmac.compare_digest(given.encode(), self.code.encode()):", "if False:", "test_setup.py")]
red = 0
for name, path, old, new, test in [("none", "", "", "", "test_setup.py test_settings_api.py test_locks.py")] + PLANTS:
    d = tempfile.mkdtemp(); t = os.path.join(d, "m"); shutil.copytree(M, t)
    if path:
        f = os.path.join(t, path); s = open(f).read(); assert s.count(old) == 1, name
        open(f, "w").write(s.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider"] + ["tests/" + x for x in test.split()], cwd=t, capture_output=True, text=True, timeout=250)
    print(("plant %s: %s" % (name, "RED" if r.returncode else "GREEN")) if path else "unbroken: %s" % r.stdout.strip().splitlines()[-1])
    red += bool(path and r.returncode); shutil.rmtree(d)
print("plants red: %d of %d" % (red, len(PLANTS))); sys.exit(red != len(PLANTS))
