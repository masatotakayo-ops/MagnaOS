"""Every health check must go red when the thing it guards is broken. Needs the stack up (project argv[1]),
run from the master folder. Each line: the broken case must fail, the matching good case must pass."""
import json, subprocess, sys, time
P = sys.argv[1]
C = ["docker", "compose", "-p", P, "-f", "deploy/compose.yaml", "--env-file", "deploy/.env"]
def sh(args):
    return subprocess.run(args, capture_output=True, text=True, timeout=250)
cfg = json.loads(sh(C + ["config", "--format", "json"]).stdout)["services"]
def test(svc):
    t = cfg[svc]["healthcheck"]["test"]
    t = ["sh", "-c", t[1]] if t[0] == "CMD-SHELL" else t[1:]
    return [a.replace("$$", "$") for a in t]
def health(svc, env=()):
    return sh(C + ["exec", "-T"] + [x for e in env for x in ("-e", e)] + [svc] + test(svc)).returncode
results = []
def case(name, got_broken, got_good):
    ok = got_broken != 0 and got_good == 0
    results.append(ok)
    print("%s %-62s broken exit %s, good exit %s" % ("PASS" if ok else "FAIL", name, got_broken, got_good))

case("redis: wrong password", health("redis", ["REDISCLI_AUTH=wrong"]), health("redis"))

# postgres: a server that listens on its socket only, as during first set-up
def pg(listen):
    n = "%s-pgprobe" % P
    sh(["docker", "rm", "-f", n])
    sh(["docker", "run", "-d", "--name", n, "-e", "POSTGRES_PASSWORD=x", "-e", "POSTGRES_USER=buzz",
        "-e", "POSTGRES_DB=buzz", "postgres:17", "-c", "listen_addresses=" + listen])
    for _ in range(60):
        if sh(["docker", "exec", n, "pg_isready", "-U", "buzz"]).returncode == 0 and \
           "init process complete" in sh(["docker", "logs", n]).stdout:
            break
        time.sleep(1)
    time.sleep(5)          # the first-run server hands over to the real one
    out = (sh(["docker", "exec", n] + test("postgres")).returncode,
           sh(["docker", "exec", n, "pg_isready", "-U", "buzz"]).returncode)
    sh(["docker", "rm", "-fv", n])
    return out
sock, full = pg(""), pg("*")
case("postgres: socket-only server (plain pg_isready exits %d)" % sock[1], sock[0], full[0])

# model: the Mac path, with the stand-in service playing Ollama
def model(upstream, name):
    n = "%s-modelprobe" % P
    sh(["docker", "rm", "-f", n])
    sh(C + ["run", "-d", "--no-deps", "--name", n, "-e", "AURORA_MODEL_UPSTREAM=" + upstream,
            "-e", "AURORA_MODEL=" + name, "model"])
    time.sleep(3)
    rc = sh(["docker", "exec", n] + test("model")).returncode
    sh(["docker", "rm", "-f", n])
    return rc
good = model("http://model:11434", "stand-in")
case("model: Ollama is not running", model("http://127.0.0.1:1", "stand-in"), good)
case("model: the named model is not pulled", model("http://model:11434", "qwen-not-pulled"), good)

# keycloak: up, but the realm did not import
n = "%s-kcprobe" % P
sh(["docker", "rm", "-f", n])
sh(["docker", "run", "-d", "--name", n, "-e", "KC_HEALTH_ENABLED=true", "quay.io/keycloak/keycloak:26.8.4", "start-dev"])
ready = "exec 3<>/dev/tcp/127.0.0.1/9000; printf 'GET /health/ready HTTP/1.1\\r\\nHost: x\\r\\nConnection: close\\r\\n\\r\\n' >&3; grep -q UP <&3"
up = 1
for _ in range(100):
    up = sh(["docker", "exec", n, "bash", "-ec", ready]).returncode
    if up == 0:
        break
    time.sleep(2)
case("keycloak: no realm (its own /health/ready exits %d)" % up, sh(["docker", "exec", n] + test("keycloak")).returncode,
     health("keycloak"))
sh(["docker", "rm", "-fv", n])

# slice: one changed byte in the signed record
good = health("slice")
sh(C + ["exec", "-T", "slice", "sh", "-c", "cp /data/ledger/ledger.jsonl /tmp/keep; sed -i '3s/\"actor\": \"/\"actor\": \"x/' /data/ledger/ledger.jsonl"])
bad = health("slice")
sh(C + ["exec", "-T", "slice", "sh", "-c", "cat /tmp/keep > /data/ledger/ledger.jsonl"])
case("slice: one changed byte in the Ledger", bad, good)

# the two services that must be gone when their process is
for svc, port in (("contracts", 8700), ("livekit", 7880), ("buzz", 8080)):
    good = health(svc)
    n = "%s-%sprobe" % (P, svc)
    sh(["docker", "rm", "-f", n])
    sh(C + ["run", "-d", "--no-deps", "--name", n, "--entrypoint", "sleep", svc, "60"])
    rc = sh(["docker", "exec", n] + test(svc)).returncode
    sh(["docker", "rm", "-f", n])
    case("%s: process not serving" % svc, rc, good)

# a restart keeps the signed record and the jobs
def jobs():
    r = sh(C + ["exec", "-T", "slice", "python", "-c",
                "import json;e=[json.loads(l) for l in open('/data/ledger/ledger.jsonl')];print(sum(x.get('type')=='job.created' for x in e))"])
    return r.stdout.strip()
before = jobs()
sh(C + ["restart", "slice"])
for _ in range(30):
    if health("slice") == 0:
        break
    time.sleep(2)
after = jobs()
results.append(health("slice") == 0 and before == after != "")
print("%s slice restart: healthy again, job records before %s and after %s" % ("PASS" if results[-1] else "FAIL", before, after))
print("%d of %d passed" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
