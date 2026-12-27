"""python3 plants.py: each break, in a copy of master, must make tests/test_workspace.py reach its end with a failure."""
import os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
P = [("a short or rewritten chain passes", "aurora_slice/workspace.py", '    if len(hashes) < count:\n', '    return None\n    if len(hashes) < count:\n'),
     ("opening skips the check", "aurora_slice/workspace.py", '        if desktop not in self.at:\n', '        if True:\n'),
     ("desktops keep their own settings", "aurora_slice/core.py", 'self.settings = holder or ', 'self.settings = '),
     ("an old desktop copy wins", "aurora_slice/restore.py", 'if not s.shared_settings:', 'if True:'),
     ("the anchor never moves on", "aurora_slice/workspace.py", 'if count > self.at.get(desktop, [0])[0]:', 'if desktop not in self.at:'),
     ("saved settings not reloaded", "aurora_slice/workspace.py", 'self.settings.values.update(', 'dict().update('),
     ("health ignores the top chain", "aurora_slice/workspace.py", 'return ["workspace ledger: %s" % out[0]]', 'return []')]
for name, f, old, new in P:
    d = tempfile.mkdtemp()
    shutil.copytree(os.path.join(HERE, "master"), d, dirs_exist_ok=True)
    s = open(os.path.join(d, f)).read(); assert s.count(old) == 1, name
    open(os.path.join(d, f), "w").write(s.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_workspace.py"], cwd=d, capture_output=True, text=True, timeout=200)
    last = r.stdout.strip().splitlines()[-1]
    print("%s  %s: %s" % ("CAUGHT" if r.returncode == 1 and re.search(r"\d+ failed", last) else "MISSED", name, last))
    shutil.rmtree(d)
