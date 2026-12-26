"""Turn each guard off, one at a time, on a copy. The injection tests must fail every time."""
import os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
C, J = "aurora_slice/core.py", "aurora_contracts/"
PLANTS = [
  ("worker requests never reach Decide", C, 'for item in new or []:', 'for item in []:'),
  ("worker requests can be approved", C, 'if "bridge" in d:\n            raise', 'if False:\n            raise'),
  ("refuse tells NOCA approve", C, 'decision="deny")', 'decision="approve")'),
  ("worker words the title", C, 'if calls:\n            title', 'if False:\n            title'),
  ("item dropped even when refusal fails", C, 'if item_id not in bridge.open:\n                del', 'if True:\n                del'),
  ("start drops what pull returns", C, 'self._follow(bridge, bridge.pull())', 'bridge.pull(); self._follow(bridge, [])'),
  ("gate lets outside_write through", J+"permissions.py", '"access", "credential", "outside_write"})\nNEVER', '"access", "credential"})\nNEVER'),
  ("an agent may approve", J+"permissions.py", 'or approver.kind != "person":', ':'),
  ("anyone signed in may approve", J+"gate.py", 'if not perm.may_approve(approver,', 'if False and perm.may_approve(approver,'),
  ("cancel keeps the gate item", C, 'self.gate.pending.pop(item_id, None)', 'pass'),
  ("denial not recorded", J+"adapters/noca.py", 'del self.open[item_id]\n        self.adapter.gate.pending.pop(item_id, None)\n        self._emit("decision.done"', 'del self.open[item_id]\n        self.adapter.gate.pending.pop(item_id, None)\n        0 and self._emit("decision.done"'),
]
caught = 0
base = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_injection.py"], cwd=H, capture_output=True, text=True)
assert base.returncode == 0, "no plant means anything: the unplanted tests fail\n" + base.stdout
print("unplanted: " + base.stdout.strip().splitlines()[-1])
for name, f, a, b in PLANTS:
    t = tempfile.mkdtemp()
    for d in ("aurora_slice", "aurora_contracts", "tests"):
        shutil.copytree(os.path.join(H, d), os.path.join(t, d))
    p = os.path.join(t, f); s = open(p).read()
    assert s.count(a) == 1, (name, s.count(a))
    open(p, "w").write(s.replace(a, b))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_injection.py"], cwd=t, capture_output=True, text=True)
    hit = r.returncode == 1
    caught += hit
    print("%s  %s  (%s)" % ("caught" if hit else "MISSED", name, r.stdout.strip().splitlines()[-1]))
    shutil.rmtree(t)
print("%d of %d plants caught" % (caught, len(PLANTS)))
