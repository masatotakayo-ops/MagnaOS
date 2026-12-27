# Three planted breaks of the merge, each must turn a test red. No Docker. python3 -B plants.py
import os, shutil, subprocess, sys, tempfile
W = os.path.dirname(os.path.abspath(__file__))
P = (("wizard model kept apart from Settings", "aurora_slice/first_run.py", '            self.top.settings.set("sys.model", owner, plan["model"], src="settings")\n', "", "tests/test_setup.py"),
     ("admin lock restored under the wrong key", "aurora_slice/workspace.py", 'table(state, "settings.locks") if', '{tuple(k.split("|")): v for k, v in table(state, "settings.locks").items()} if', "tests/test_locks.py"),
     ("a setting nothing reads can be saved", "aurora_slice/settings_api.py", "    if key not in LIVE:\n        raise", "    if False:\n        raise", "tests/test_settings_api.py"))
red = 0
for name, f, old, new, test in P:
    t = tempfile.mkdtemp(); shutil.copytree(os.path.join(W, "master"), t + "/m")
    s = open(t + "/m/" + f).read(); assert s.count(old) == 1, name
    open(t + "/m/" + f, "w").write(s.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", test], cwd=t + "/m", capture_output=True, text=True, timeout=200)
    red += r.returncode != 0
    print(name, "->", "RED" if r.returncode else "GREEN", "|", r.stdout.strip().split("\n")[-1]); shutil.rmtree(t)
print("planted breaks red: %d of %d" % (red, len(P))); sys.exit(red != len(P))
