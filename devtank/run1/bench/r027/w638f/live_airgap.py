"""python3 -B live_airgap.py <tree> <project> : one full stack, a listener OUTSIDE the compose network,
air-gapped mode off and on. Always ends with down -v. Exit 0 only if every check passes."""
import json, os, subprocess, sys, time, urllib.error, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
TREE, P = os.path.abspath(sys.argv[1]), sys.argv[2]
DEPLOY, NET, EAR = os.path.join(TREE, "deploy"), P + "_outside", P + "-listener"
T0, FAILS, PASSES = time.time(), [], []

def sh(*a, env=None, check=True, timeout=400):
    r = subprocess.run(a, capture_output=True, text=True, timeout=timeout, env=dict(os.environ, **(env or {})))
    if check and r.returncode:
        raise RuntimeError("%s -> %s %s" % (" ".join(a[:8]), r.returncode, (r.stdout + r.stderr)[-1500:]))
    return r.stdout

def dc(*a, **k):
    return sh("docker", "compose", "-p", P, "-f", os.path.join(DEPLOY, "compose.yaml"), "-f",
              os.path.join(HERE, "override.yaml"), "--env-file", os.path.join(DEPLOY, ".env"), *a, **k)

def check(name, ok, got=""):
    (PASSES if ok else FAILS).append(name)
    print("%s  %s  [%s]" % ("PASS" if ok else "FAIL", name, str(got)[:230]), flush=True)

def at(what):
    print("## %s at %d s" % (what, time.time() - T0), flush=True)

def cid(service):
    return dc("ps", "-q", service).strip()

def ip(container, net):
    return sh("docker", "inspect", "-f", '{{(index .NetworkSettings.Networks "%s").IPAddress}}' % net, container).strip()

def http(path, body=None, token=None, timeout=60):
    h = {"Host": "slice", "Content-Type": "application/json"}
    if token:
        h["Cookie"] = token
    req = urllib.request.Request("http://%s:8765%s" % (ip(cid("slice"), P + "_default"), path),
                                 None if body is None else json.dumps(body).encode(), h)
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=timeout) as r:
            return r.status, json.loads(r.read() or b"{}"), r.headers
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}"), e.headers
    except OSError as e:
        return 0, {"error": str(e)}, {}

def signin(name):
    pw = dict(l.split("=", 1) for l in open(os.path.join(DEPLOY, ".env")).read().split())["STAGING_PASSWORD"]
    code, out, headers = http("/signin", {"username": name, "password": pw})
    if code != 200:
        raise RuntimeError("sign-in %s %s" % (code, out))
    return "; ".join(c.split(";")[0] for c in headers.get_all("Set-Cookie"))

def heard():
    lines = sh("docker", "logs", EAR).splitlines()
    return sum(l.startswith("CONNECT") for l in lines), sum(l.startswith("REQUEST POST") for l in lines)

def refused():
    """(chain, target) for every refusal in every signed Ledger."""
    code = ("import glob,json\n"
            "for f in glob.glob('/data/*/ledger.jsonl'):\n"
            "  for l in open(f):\n"
            "    e=json.loads(l)\n"
            "    if e['type']=='admin.action' and e['data'].get('act')=='refused outside call': print(f.split('/')[2], e['data']['obj'])\n")
    return [tuple(l.split(" ", 1)) for l in dc("exec", "-T", "slice", "python", "-B", "-c", code).splitlines()]

def air(token, on):
    code, out, _ = http("/settings", {"key": "sys.airgap", "value": on}, token)
    check("air-gapped set to %s from Settings, no restart" % on, code == 200, (code, out))

def ask(token, desktop, words):
    return http("/say", {"text": words, "desktop": desktop}, token)[:2]

def recreate(env):
    dc("up", "-d", "--wait", "--wait-timeout", "240", "slice", "model", env=env)

def main():
    sh("docker", "network", "create", NET)
    sh("docker", "run", "-d", "--name", EAR, "--network", NET, "--network-alias", "outside", "-v",
       os.path.join(HERE, "listener.py") + ":/l.py:ro", "python:3.12-alpine", "python", "-u", "/l.py")
    out_ip = ip(EAR, NET)
    sh("sh", os.path.join(DEPLOY, "up.sh"), P, timeout=420)
    at("stack up")

    print("=== A. the slice's model setting points at http://outside:11434")
    recreate({"T_URL": "http://outside:11434"})
    sh("docker", "network", "connect", NET, cid("slice"))
    print("proxy variables in slice:", dc("exec", "-T", "slice", "sh", "-c", "env | grep -ci proxy || true").strip())
    ada = signin("ada")
    code, out = ask(ada, "plant", "what is our line yield today")
    check("control, air-gap off: the outside listener gets the prompt", code == 200 and heard()[1] == 1, (code, out, heard()))
    air(ada, True)
    before, had = heard(), len(refused())
    ada = signin("ada")
    check("sign-in still works (Keycloak is inside)", True)
    for desktop, words in (("plant", "what is the secret plan"), ("finance", "what is the payroll total")):
        code, out = ask(ada, desktop, words)
        check("air-gap on: Ask on %s is refused with its reason" % desktop,
              code == 503 and "air-gapped: outside is outside this server" in out.get("error", ""), (code, out))
    code, out, _ = http("/model/ask", {"text": "a secret", "desktop": "plant"}, ada)
    check("air-gap on: /model/ask is refused", code == 409 and "air-gapped" in out.get("error", ""), (code, out))
    code, out, _ = http("/settings", token=ada)
    row = next((r for r in out.get("rows", []) if r["key"] == "sys.model"), {})
    check("air-gap on: Settings still opens and says the model is unreachable", code == 200 and row.get("reachable") is False, (code, row))
    check("air-gap on: the listener got NOTHING, not one connection", heard() == before, (before, heard()))
    new = refused()[had:]
    check("each of the 4 refused calls is in a Ledger", [t for _, t in new] == ["outside"] * 4, new)
    for path in ("/team?desktop=plant", "/meetings?desktop=plant"):
        code, out, _ = http(path, token=ada)
        check("air-gap on: %s still served from inside the stack" % path.split("?")[0], code == 200, (code, out))
    holds = http("/board?desktop=plant", token=ada)[1].get("decide", [])
    gid = next((x["id"] for x in holds if x["may_approve"] and "group" in (x["title"] + x["body"]).lower()), None)
    print("holds:", [(x["id"], x["title"][:60], x["may_approve"]) for x in holds])
    code, out, _ = http("/decide", {"id": gid, "decision": "approve", "desktop": "plant"}, ada)
    check("air-gap on: an approved Buzz group set-up goes through (E0127 found Buzz refused)", code == 200 and gid, (gid, code, out))
    code, out, _ = http("/team?desktop=plant", token=ada)
    check("air-gap on: the group is then read back from Buzz", code == 200 and bool(out.get("group") or out.get("groups")), (out.get("group"), out.get("groups")))
    check("air-gap on: still nothing outside", heard() == before, (before, heard()))
    air(ada, False)
    n = heard()[1]
    code, out = ask(ada, "plant", "what is our scrap rate")
    check("control, off again: the same running slice reaches the listener", code == 200 and heard()[1] == n + 1, (code, heard()))
    at("part A done")

    print("=== B. the model service's upstream points at http://%s:11434 (an address, no name)" % out_ip)
    recreate({"T_UP": "http://%s:11434" % out_ip})
    sh("docker", "network", "connect", NET, cid("model"))
    ada = signin("ada")
    n = heard()[1]
    code, out = ask(ada, "plant", "what is our output this week")
    check("control, air-gap off: the listener gets the forwarded prompt", code == 200 and heard()[1] == n + 1, (code, out, heard()))
    air(ada, True)
    dc("restart", "slice")
    for _ in range(60):
        if http("/state")[0] == 401:
            break
        time.sleep(1)
    ada = signin("ada")
    before, had = heard(), len(refused())
    code, out = ask(ada, "plant", "what is the hidden forecast")
    check("air-gap on, after a slice restart: Ask through the model service is refused",
          code == 503 and "air-gapped: %s is outside" % out_ip in out.get("error", ""), (code, out))
    http("/settings", token=ada)
    check("air-gap on: the listener got NOTHING from the model service", heard() == before, (before, heard()))
    new = refused()[had:]
    check("the model service's 2 refusals are in the Ledger", [t for _, t in new] == [out_ip] * 2, new)
    code, out, _ = http("/settings", token=ada)
    chains = refused()
    print("refusals per chain:", {c: sum(1 for x, _ in chains if x == c) for c, _ in chains})
    bad = dc("exec", "-T", "slice", "python", "-B", "deploy/staging/slice_service.py", "health", check=False, timeout=200)
    check("every signed Ledger verifies", "FAILED" not in bad and "Traceback" not in bad, bad[-200:])
    at("part B done")

try:
    main()
except Exception as e:
    check("the check ran to the end", False, "%s: %s" % (type(e).__name__, e))
finally:
    if os.path.exists(os.path.join(DEPLOY, ".env")):
        subprocess.run(["docker", "rm", "-f", EAR], capture_output=True)
        dc("down", "-v", "--remove-orphans", check=False)
        os.unlink(os.path.join(DEPLOY, ".env"))
    subprocess.run(["docker", "rm", "-f", EAR], capture_output=True)
    subprocess.run(["docker", "network", "rm", NET], capture_output=True)
    f = "label=com.docker.compose.project=" + P
    print("containers left: %d, volumes left: %d" % (len(sh("docker", "ps", "-aq", "--filter", f).split()),
                                                     len(sh("docker", "volume", "ls", "-q", "--filter", f).split())))
    print("TOTAL %d PASS, %d FAIL in %d s" % (len(PASSES), len(FAILS), time.time() - T0))
sys.exit(1 if FAILS else 0)
