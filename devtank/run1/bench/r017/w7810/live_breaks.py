"""python3 live_breaks.py FIRST LAST : plant one break in a copy of master, bring the stack up, run the
live check, and count it caught only when the named check prints FAIL and the probe still reaches its end."""
import pathlib, shutil, subprocess, sys, tempfile
M = pathlib.Path(__file__).resolve().parent / "master"
B = [
 ("a member of another desktop may read", "deploy/staging/slice_service.py",
  '                perm.check(p, "read", desktop, data_class="internal")\n', '                pass\n', "two users"),
 ("agent added as plain member, not bot", "deploy/staging/slice_service.py",
  '{"agent": "bot", "service": "admin"}', '{"agent": "member", "service": "admin"}', "real Buzz"),
 ("LiveKit server holds another key than the slice", "deploy/compose.yaml",
  'LIVEKIT_KEYS: "aurora: ${LIVEKIT_SECRET:?run deploy/up.sh}"\n      AURORA_MODEL_URL',
  'LIVEKIT_KEYS: "aurora: ${AURORA_BUZZ_SEED:?run deploy/up.sh}"\n      AURORA_MODEL_URL', "LiveKit room"),
 ("a raised budget is ignored", "aurora_slice/core.py",
  'limit = self.caps.get(job.desktop, limit)', 'limit = min(self.caps.values(), default=limit)\n        limit = 0 if self.caps else limit', "budget stops"),
 ("relay keys not named again after a restart", "aurora_slice/buzz_live.py",
  '        self.pubkey(who)        # after', '        pass        # after', "survive the restart"),
 ("restart drops the volumes", "deploy/restart_check.sh", '$C down >/dev/null', '$C down -v >/dev/null', "survive the restart"),
]
def sh(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, timeout=400).stdout
caught = run = 0
for n, (name, path, old, new, check) in enumerate(B[int(sys.argv[1]):int(sys.argv[2])], int(sys.argv[1])):
    d = pathlib.Path(tempfile.mkdtemp()) / "m"
    shutil.copytree(M, d, ignore=shutil.ignore_patterns(".env", "__pycache__"))
    f = d / path
    text = f.read_text()
    assert text.count(old) == 1, (name, text.count(old))
    f.write_text(text.replace(old, new))
    p = "r17c001b%d" % n
    restart = check == "survive the restart"
    try:
        sh("sh deploy/up.sh %s" % p, d)
        if restart:
            out = sh("sh deploy/restart_check.sh %s" % p, d)
        else:
            out = sh("docker compose -p %s -f deploy/compose.yaml --env-file deploy/.env exec -T -e PW=$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env) slice python deploy/staging/live_check.py" % p, d)
    finally:
        sh("docker compose -p %s -f deploy/compose.yaml --env-file deploy/.env down -v" % p, d)
    hit = [l for l in out.splitlines() if l.startswith("FAIL") and check in l]
    ok = bool(hit) and "PROBE-END" in out
    run, caught = run + 1, caught + ok
    print("%s %s -> %s" % ("CAUGHT" if ok else "MISSED", name, (hit[0] if hit else out[-300:])[:220]), flush=True)
    shutil.rmtree(d.parent)
print("%d of %d planted breaks caught" % (caught, run))
sys.exit(0 if run and caught == run else 1)
