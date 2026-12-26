"""One planted break per clause, local mode (a new process before and after). Run from w8341."""
import os, shutil, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
BREAKS = [   # name, [(file, old, new)], action between the two processes
    ("clean", [], None),
    ("ledger rolled back to an older copy (still verifies)", [], "rollback"),
    ("ledger volume lost", [], "lose"),
    ("open Decide items not restored", [("aurora_slice/restore.py", 's.board.decide.update(state.get("board.decide", {}))', "pass")], None),
    ("held sends not restored in the gate", [("aurora_slice/restore.py", 's.gate.pending.update(table(state, "gate.pending"))', "pass")], None),
    ("what to do on yes not restored", [("aurora_slice/restore.py", 's.then.update(table(state, "slice.then"))', "pass")], None),
    ("a cancelled job comes back queued", [("aurora_slice/restore.py", "    j.__dict__.update(d)\n", "    d['state'] = 'queued' if d['state'] == 'cancelled' else d['state']\n    j.__dict__.update(d)\n")], None),
    ("messages not reloaded", [("aurora_slice/mocks.py", "                self.log = json.load(f)", "                pass")], None),
    ("Decide numbers restart at 1", [("aurora_slice/restore.py", "s.gate._n = itertools.count(max(used, default=0) + 1)", "s.gate._n = itertools.count(1)")], None),
    ("front door desktop check removed only", [("aurora_slice/server.py", 'perm.check(p, "read", desktop, data_class="internal")', "pass")], None),
    ("front door and approver rule removed", [("aurora_slice/server.py", 'perm.check(p, "read", desktop, data_class="internal")', "pass"),
        ("aurora_contracts/permissions.py", 'return effect != "access" and desktop in approver.desktops and approver.id == requester_id', "return True")], None),
]
for name, edits, action in BREAKS:
    t = tempfile.mkdtemp(); m = t + "/m"; d = t + "/ledger"
    shutil.copytree(M, m, ignore=shutil.ignore_patterns("__pycache__"))
    for f, old, new in edits:
        s = open(m + "/" + f).read(); assert s.count(old) == 1, (name, old)
        open(m + "/" + f, "w").write(s.replace(old, new))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    run = lambda phase, **k: subprocess.run([sys.executable, m + "/deploy/staging/restart_check.py", "local", d, phase],
                                            env=env, capture_output=True, text=True, timeout=120, **k)
    if action == "rollback":   # a copy of the volume taken at first start, put back during the outage
        subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); from aurora_slice import core; core.Slice(folder=%r)" % (m, d)], check=True, env=env)
        shutil.copytree(d, t + "/old")
    b = run("before")
    if action:
        shutil.rmtree(d)
        if action == "rollback":
            shutil.copytree(t + "/old", d)
    a = run("after", input=b.stdout)
    fails = [l.split()[1] for l in (b.stderr + a.stderr).splitlines() if l.startswith("FAIL")]
    print("%-55s before rc=%d after rc=%d failed=%s%s" % (name, b.returncode, a.returncode, fails,
          "" if a.returncode == 0 or fails else " " + a.stderr.strip().splitlines()[-1][:90]))
    if action == "rollback":
        print("   " + next(l for l in a.stderr.splitlines() if " R2 " in l))
    shutil.rmtree(t)
