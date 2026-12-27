"""python3 -B live.py <tree> <project> [full|change]: the Settings check on the running staging stack.
full: up, default, change in the browser, effect per desktop, down (volumes kept), up, effect again, down -v.
change: the same without the down and up (used for the planted break). Every line is PASS or FAIL."""
import json, os, socket, subprocess, sys, threading, time, urllib.error, urllib.request

W = os.path.dirname(os.path.abspath(__file__))
TREE, P, KIND = os.path.abspath(sys.argv[1]), sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "full")
DEPLOY = os.path.join(TREE, "deploy")
C = ["docker", "compose", "-p", P, "-f", DEPLOY + "/compose.yaml", "--env-file", DEPLOY + "/.env"]
DESKS = (("plant", "lena"), ("finance", "pete"), ("personal", "lena"))
SET = {"sys.airgap": True, "sys.model": "stand-in-b", "aur.worker_answer": "refuse-only"}
FAILS, T0 = [], time.time()

def sh(*a, **kw):
    r = subprocess.run(a, capture_output=True, text=True, timeout=500, **kw)
    if r.returncode:
        print("CMD FAILED", a[-4:], r.stdout[-600:], r.stderr[-900:])
    return r.stdout.strip()

def say(ok, what, seen=""):
    print("%s  %s %s" % ("PASS" if ok else "FAIL", what, seen), flush=True)
    if not ok:
        FAILS.append(what)

def pipe(a, b):
    try:
        while data := a.recv(65536):
            b.sendall(data)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try: s.shutdown(socket.SHUT_RDWR)
            except OSError: pass

def forward(ip):
    """A loopback port that reaches the slice: the stack publishes none."""
    ls = socket.socket(); ls.bind(("127.0.0.1", 0)); ls.listen(64)
    def serve():
        while True:
            c, _ = ls.accept()
            u = socket.create_connection((ip, 8765))
            for x, y in ((c, u), (u, c)):
                threading.Thread(target=pipe, args=(x, y), daemon=True).start()
    threading.Thread(target=serve, daemon=True).start()
    return "http://127.0.0.1:%d" % ls.getsockname()[1]

def up(label):
    t = time.time()
    sh("sh", DEPLOY + "/up.sh", P)
    cid = sh(*C, "ps", "-q", "slice")
    ip = sh("docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", cid)
    started = sh("docker", "inspect", "-f", "{{.State.StartedAt}}", cid)
    print("## %s: stack up in %d s, slice started %s" % (label, time.time() - t, started), flush=True)
    return forward(ip), cid, started

def tokens():
    pw = next(l.split("=", 1)[1] for l in open(DEPLOY + "/.env").read().split() if l.startswith("STAGING_PASSWORD="))
    code = ("import sys,json; sys.path[:0]=['/app','/app/deploy/staging']; from live_check import token; "
            "print(json.dumps({u: token(u) for u in ('ada','lena','pete')}))")
    return json.loads(sh(*C, "exec", "-T", "-e", "PW=" + pw, "slice", "python", "-B", "-c", code))

def call(base, tok, path, body=None):
    req = urllib.request.Request(base + path, None if body is None else json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")

def effects(base, tk, want, label):
    """What each desktop DOES now, not what the settings page says."""
    count = 0
    for d, u in DESKS:
        status = call(base, tk[u], "/say", {"text": "show status", "desktop": d})[1].get("said", "")
        asked = call(base, tk[u], "/model/ask", {"text": "hello", "desktop": d})[1]
        views = call(base, tk[u], "/workspace")[1].get("desktops", {})
        key = d if d != "personal" else next((k for k in views if k.startswith("p_")), "none")
        got = {"sys.airgap": status.endswith("air-gapped"), "sys.model": asked.get("model"),
               "aur.worker_answer": views.get(key, {}).get("worker_answer")}
        expect = dict(want, **{"sys.model": want["sys.model"] or "stand-in"})
        if ("Asked for %s." % expect["sys.model"]) not in asked.get("said", ""):
            got["sys.model"] = "service was asked: " + asked.get("said", "")[-30:]
        ok = sum(got[k] == expect[k] for k in expect)
        count += ok
        say(ok == 3, "%s: %s does %d of 3" % (label, d, ok), json.dumps(got, sort_keys=True))
    print("## %s: %d of 9 desktop effects as set" % (label, count))

def chains():
    code = ("import json,glob,os,sys; sys.path[:0]=['/app']; from aurora_slice.ledger import check_folder\n"
            "out={}\n"
            "for f in sorted(glob.glob('/data/*/ledger.jsonl')):\n"
            "    d=os.path.dirname(f); bad,es=check_folder(d)\n"
            "    ks=[e['data']['key'] for e in es if e['type']=='setting.changed']\n"
            "    n=os.path.basename(d); out['personal' if n.startswith('p_') else n]={'bad':len(bad),'entries':len(es),'changed':ks}\n"
            "print(json.dumps(out))")
    return json.loads(sh(*C, "exec", "-T", "slice", "python", "-B", "-c", code))

def once(label):
    got = chains()
    for name, v in got.items():
        print("   %s chain %-10s entries %3d, setting.changed %d, verify problems %d" % (label, name, v["entries"], len(v["changed"]), v["bad"]))
    top = got.pop("_workspace", {"changed": [], "bad": 1})
    say(sorted(top["changed"]) == sorted(SET) and not top["bad"], "%s: workspace chain holds each of 3 changes exactly once" % label, top["changed"])
    say(all(not v["changed"] and not v["bad"] for v in got.values()) and len(got) >= 3,
        "%s: %d desktop chains hold no settings entry" % (label, len(got)))

def browser(base, tk, mode, shot):
    env = dict(os.environ, BASE=base, ADA=tk["ada"], PETE=tk["pete"], MODE=mode, SHOT=os.path.join(W, shot),
               NODE_PATH="/opt/node22/lib/node_modules")
    r = subprocess.run(["node", W + "/browser.js"], capture_output=True, text=True, timeout=120, env=env)
    out = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else {"fail": r.stderr[-600:]}
    print("   browser:", json.dumps(out))
    return out

def main():
    base, cid, started = up("first start")
    tk = tokens()
    default = {"sys.airgap": False, "sys.model": "", "aur.worker_answer": "in-scope"}
    effects(base, tk, default, "default")
    out = browser(base, tk, "change", "screen_%s.png" % P)
    say(all(out.get("post " + k, [0, {}])[0] == 200 and out["post " + k][1].get("changed") for k in SET),
        "an admin changes 3 settings on the served screen")
    say(out.get("pete_saw_it_after_ms") is not None and out.get("pete_reloads") == 0,
        "a second open screen shows the change with no reload", "%s ms" % out.get("pete_saw_it_after_ms"))
    say(out.get("pete_after", {}) and not any(out["pete_after"][k][1] for k in SET), "a member's controls are disabled")
    refused = [call(base, tk["lena"], "/settings", {"key": "sys.airgap", "value": False})[0],
               call(base, tk["ada"], "/settings", {"key": "sys.model", "value": "nope"})[0],
               call(base, tk["ada"], "/settings", {"key": "sys.magicdns", "value": False})[0]]
    say(refused == [409, 409, 409], "refused: member, unknown model, unconnected setting", refused)
    same = [call(base, tk["ada"], "/settings", {"key": k, "value": v}) for k, v in SET.items()]
    say(all(c == 200 and not r["changed"] for c, r in same), "setting the same values again changes nothing")
    effects(base, tk, SET, "after change, no restart")
    say(sh("docker", "inspect", "-f", "{{.State.StartedAt}}", cid) == started, "the slice was not restarted")
    once("before down")
    if KIND == "full":
        sh(*C, "down")          # containers gone, volumes kept
        left = sh("docker", "ps", "-aq", "--filter", "label=com.docker.compose.project=" + P)
        say(not left, "full stack down: no container left")
        base, cid, again = up("second start")
        tk = tokens()
        say(again != started, "a new slice process")
        effects(base, tk, SET, "after down and up")
        out = browser(base, tk, "read", "screen_%s_after.png" % P)
        say({k: out.get("ada_before", {}).get(k, [None])[0] for k in SET} ==
            {"sys.airgap": "true", "sys.model": "stand-in-b", "aur.worker_answer": "refuse-only"},
            "the screen shows the 3 values after the restart")
        once("after up")

try:
    main()
except Exception as e:
    say(False, "the run broke:", "%s %s" % (type(e).__name__, str(e)[:500]))
finally:
    if os.path.exists(DEPLOY + "/.env"):
        sh(*C, "down", "-v", "--remove-orphans")
        os.remove(DEPLOY + "/.env")
    print("containers left:", len(sh("docker", "ps", "-aq", "--filter", "label=com.docker.compose.project=" + P).split()))
    print("RESULT %s: %d failed, %d s" % (P, len(FAILS), time.time() - T0))
