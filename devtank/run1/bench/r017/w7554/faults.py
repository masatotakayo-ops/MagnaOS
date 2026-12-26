"""Plant one fault at a time in a copy of master/ and run the check without Docker. A fault counts only
if FAIL lines appear; the unchanged copy must be green first."""
import pathlib, shutil, subprocess, sys, tempfile
W = pathlib.Path(__file__).resolve().parent
WS, PERM = "aurora_slice/workspace.py", "aurora_contracts/permissions.py"
GUARD = ("            if named not in allowed:\n                raise", "            if named not in self.desks:\n                raise")
FAULTS = {
    "no fault (baseline)": [],
    "state reads any desktop": [(WS, *GUARD)],
    "no desktop check at either door": [(WS, *GUARD), (WS, "if named is not None and named not in space.mine(p):", "if False:")],
    "a member approves another member's effect": [(PERM, "desktop in approver.desktops and approver.id == requester_id", "desktop in approver.desktops")],
    "state merges every desktop's events": [(WS, '"events": [e for e in app.ledger.feed()', '"events": [e for x in SPACE.desks.values() for e in x.ledger.feed()'),
                                            (WS, "def state(app, desktop, after):", "SPACE = None\ndef state(app, desktop, after):"),
                                            (WS, "    space = Workspace(stories, root)\n", "    global SPACE\n    space = SPACE = Workspace(stories, root)\n"),
                                            (WS, 'if e["seq"] > after and e["desktop"] in (desktop, "workspace")]', 'if e["seq"] > after]')],
    "one Decide board for all desktops": [(WS, "    def mine(self, p):", "    def share(self):\n        first, *rest = self.desks.values()\n        for s in rest:\n            s.board.decide = first.board.decide\n\n    def mine(self, p):"),
                                          (WS, "    space = Workspace(stories, root)\n", "    space = Workspace(stories, root)\n    space.share()\n")],
    "Owner setting reaches one desktop only": [(WS, "            for d in allowed:\n", "            for d in allowed[:1]:\n")],
    "one lock for all desktops": [(WS, "self.desks[d], self.locks[d] = Slice(story, os.path.join(root, d)), threading.RLock()",
                                   "self.desks[d], self.locks[d] = Slice(story, os.path.join(root, d)), self.__dict__.setdefault('one', threading.RLock())")],
}
bad = 0
for name, edits in FAULTS.items():
    t = pathlib.Path(tempfile.mkdtemp()) / "m"
    shutil.copytree(W / "master", t)
    for f, a, b in edits:
        s = (t / f).read_text()
        assert s.count(a) == 1, (name, a, s.count(a))
        (t / f).write_text(s.replace(a, b))
    try:
        r = subprocess.run([sys.executable, str(t / "deploy/staging/two_desktops_check.py"), "--local"], capture_output=True, text=True, timeout=200)
        out, code = r.stdout + r.stderr, r.returncode
    except subprocess.TimeoutExpired as e:
        out, code = "TIMEOUT", -1
    fails = [l for l in out.splitlines() if l.startswith("FAIL")]
    ok = (code == 0 and not fails) if not edits else bool(fails)
    bad += not ok
    print("%s %s: exit %d, %d FAIL lines" % ("OK  " if ok else "MISS", name, code, len(fails)))
    for l in fails[:3]:
        print("      " + l[:170])
    if not fails and code:
        print(out[-600:])
    shutil.rmtree(t.parent)
print("missed: %d" % bad)
