"""python3 plants.py : each planted fault on a copy of master must turn tests/test_gate_setup.py red."""
import pathlib, shutil, subprocess, sys, tempfile
M = pathlib.Path(__file__).resolve().parent / "master"
B = [("a budget raise applies at once", "aurora_slice/core.py", "        if not raising:\n", "        if True:\n"),
     ("the group skips the gate", "aurora_slice/core.py", '        return self._hold_setup(admin, "buzz.setup_group"',
      '        self.doing["x"] = {}\n        Buzz(self.buzz_mock.as_signer(admin.id), gates.Gate(relaxed=()), self.ledger, {}).call(admin, *[plan[0][0], desktop, plan[0][1]])\n        del self.doing["x"]\n        return self._hold_setup(admin, "buzz.setup_group"'),
     ("the yes is not used up", "aurora_contracts/gate.py", "self._approved.pop(approval, None) ==", "self._approved.get(approval) =="),
     ("part-made group starts over", "aurora_slice/core.py", '                if n < got["done"]:\n', '                if n < 0:\n'),
     ("an open raise survives a lower budget", "aurora_slice/core.py", "and not (raising and old == spec):", "and raising and old != spec:"),
     ("admin sentence reaches one desktop only", "aurora_slice/workspace.py", "        return mine\n", "        return None\n")]
def run(root):
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_gate_setup.py"],
                       cwd=root, capture_output=True, text=True)
    return r.returncode, r.stdout.strip().splitlines()[-1]
print("unbroken:", run(M)[1])
caught = 0
for name, path, old, new in B:
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t, "m"); shutil.copytree(M, d, ignore=shutil.ignore_patterns("__pycache__", ".env"))
        f = d / path; s = f.read_text(); assert s.count(old) == 1, (name, s.count(old))
        f.write_text(s.replace(old, new)); rc, last = run(d); caught += rc == 1
        print("%s %s: %s" % ("CAUGHT" if rc == 1 else "MISSED", name, last))
print("%d of %d planted faults caught" % (caught, len(B)))
