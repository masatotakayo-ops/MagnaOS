"""python3 breaks.py <project> [numbers 0-5; 0 is no fault; about 60 to 90 s each]: plant one fault at a time in a copy of master, give the slice a fresh
Ledger, run two_desktops.py start and finish, and show which checks turn red. Each fault must apply."""
import os, shutil, subprocess, sys, tempfile
HERE, P = os.path.dirname(os.path.abspath(__file__)), sys.argv[1]
SVC = "deploy/staging/slice_service.py"
BREAKS = [
    ("front does not check the door's desktop", "aurora_slice/server.py",
     'perm.check(p, "read", desktop, data_class="internal")', 'pass'),
    ("any member of a desktop may approve a colleague's hold", "aurora_contracts/permissions.py",
     'approver.desktops and approver.id == requester_id', 'approver.desktops'),
    ("both doors write one Ledger folder", SVC, '"/data/ledger-finance"', '"/data/ledger"'),
    ("workspace settings allowed through a desktop door", SVC,
     "s.app._setting = s.app.set_worker_requests = _one_holder_missing", "pass"),
    ("the finance door never serves", SVC, "for s in doors[1:]:", "for s in []:"),
]
tmp = tempfile.mkdtemp()
tree = os.path.join(tmp, "m")
shutil.copytree(os.path.join(HERE, "master"), tree)
env = tree + "/deploy/.env"
with open(env, "w") as f:
    for n in ("DB_PASSWORD", "REDIS_PASSWORD", "BUZZ_RELAY_KEY", "BUZZ_HOOK_SECRET", "KC_ADMIN_PASSWORD",
              "STAGING_PASSWORD", "LIVEKIT_SECRET"):
        f.write("%s=%s\n" % (n, os.urandom(32).hex()))
pw = [l.split("=", 1)[1].strip() for l in open(env) if l.startswith("STAGING")][0]
c = ["docker", "compose", "-p", P, "-f", tree + "/deploy/compose.yaml", "--env-file", env]
ALL = [("no fault", SVC, "", "")] + BREAKS

def run(args):
    return subprocess.run(c + args, capture_output=True, text=True)

try:
    # Keycloak, contracts, and the model stay up; only the slice and its Ledger volume are new per fault.
    if run(["up", "-d", "--wait", "--wait-timeout", "220", "contracts", "model"]).returncode:
        sys.exit("the services under the slice did not come up: no fault was tried")
    for name, path, old, new in [ALL[int(i)] for i in sys.argv[2:]] or ALL:
        original = open(os.path.join(tree, path)).read()
        if old:
            assert original.count(old) == 1, "fault does not apply: " + name
            open(os.path.join(tree, path), "w").write(original.replace(old, new))
        print("== " + name, flush=True)
        run(["rm", "-sf", "slice"])
        subprocess.run(["docker", "volume", "rm", P + "_ledger"], capture_output=True)
        up = run(["up", "-d", "--no-deps", "--wait", "--wait-timeout", "40", "slice"])
        if up.returncode:
            print("RED at start-up: " + run(["ps", "-a", "--format", "{{.Service}} {{.State}} {{.Health}}", "slice"]).stdout.strip())
            why = run(["logs", "--no-log-prefix", "--tail", "3", "slice"]).stdout.strip()
            cid = run(["ps", "-q", "slice"]).stdout.strip()
            last = cid and subprocess.run(["docker", "inspect", "-f", "{{range .State.Health.Log}}{{.ExitCode}} {{.Output}}{{end}}", cid],
                                          capture_output=True, text=True).stdout.strip()
            print(("why: " + why[-300:]) if why else ("health check says: " + (last or "")[-300:]), flush=True)
        else:
            for phase in ("start", "finish"):
                r = run(["exec", "-T", "-e", "PW=" + pw, "slice", "python", "deploy/staging/two_desktops.py", phase])
                bad = [l[:200] for l in r.stdout.splitlines() if l.startswith("FAIL")]
                print("\n".join(bad + [phase + ": " + (r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1]]), flush=True)
        open(os.path.join(tree, path), "w").write(original)
finally:
    run(["down", "-v"])
    shutil.rmtree(tmp)
