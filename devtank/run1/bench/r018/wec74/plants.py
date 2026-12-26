"""python3 plants.py : plant one break per clause of the two gated effects in a copy of master; each must fail
tests/test_staging.py. No Docker. About 1 minute."""
import pathlib, shutil, subprocess, sys, tempfile
M = pathlib.Path(__file__).resolve().parent / "master"
B = [
 ("budget applied when asked, before a yes", "aurora_slice/core.py",
  '        return self._hold_admin(p, "budget.set"', '        self.caps[desktop] = float(amount)\n        return self._hold_admin(p, "budget.set"'),
 ("group sent to Buzz when asked, before a yes", "aurora_slice/core.py",
  '        return self._hold_admin(admin, "buzz.setup_group"',
  '        self.buzz_mock.as_signer(admin.id)({"kind": 9007, "tags": [["h", self.channel]], "content": ""})\n        return self._hold_admin(admin, "buzz.setup_group"'),
 ("a member may approve an access change (both guards off)", "aurora_contracts/permissions.py",
  'return effect != "access" and desktop in approver.desktops and approver.id == requester_id', 'return desktop in approver.desktops'),
 ("asked twice is held twice", "aurora_slice/core.py",
  'if old == spec and i in self.board.decide:\n                return i\n        try:', 'if False:\n                return i\n        try:'),
 ("a finished set-up is asked again", "aurora_slice/core.py", '"setup_group" for e in', '"never" for e in'),
 ("no warning shown on the Decide item", "aurora_slice/core.py", 'if job and e["type"] == "budget.warn"', 'if False and e["type"] == "budget.warn"'),
]
caught = 0
for name, path, old, new in B:
    d = pathlib.Path(tempfile.mkdtemp()) / "m"
    shutil.copytree(M, d, ignore=shutil.ignore_patterns(".env", "__pycache__"))
    text = (d / path).read_text()
    assert text.count(old) == 1, (name, text.count(old))
    (d / path).write_text(text.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_staging.py"],
                       cwd=d, capture_output=True, text=True, timeout=200)
    ok = r.returncode == 1
    caught += ok
    print("%s %s: %s" % ("CAUGHT" if ok else "MISSED", name, r.stdout.strip().splitlines()[-1]))
    shutil.rmtree(d.parent)
print("%d of %d planted breaks caught" % (caught, len(B)))
