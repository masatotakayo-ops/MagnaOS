"""Restart contract: what must be the same after `docker compose down` (no -v) and up again.
  restart_check.py before          makes jobs J1 done, J2 refused, J3 held; prints the anchor as JSON
  restart_check.py after < anchor  checks the new process against the anchor, then approves J3
The anchor is kept OUTSIDE the ledger volume: a chain that verifies may still be an older one.
`local DIR before|after` runs the same checks without Docker (mock sign-in, a new process each time)."""
import collections, json, os, sys, threading, time, urllib.error, urllib.parse, urllib.request
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from aurora_contracts import events
from aurora_slice import core, ledger

def stack():
    import keycloak
    def token(user):
        form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora",
                                       "username": user, "password": os.environ["PW"]}).encode()
        with urllib.request.urlopen(keycloak.ISSUER + "/protocol/openid-connect/token", form, timeout=10) as r:
            return json.load(r)["access_token"]
    return "http://127.0.0.1:8765", "/data/ledger", token

def local(folder):
    from aurora_slice import server
    s = server.make(0, core.load_story(os.environ.get("AURORA_STORY") or None), folder)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    desk = {"lena": ("plant",), "pete": ("finance",)}
    return ("http://127.0.0.1:%d" % s.server_port, folder,
            lambda u: s.realm.token(u, desktops=desk[u], now=time.time()))

def call(url, tok, body=None):
    req = urllib.request.Request(url, body and json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)

def disk(folder):
    """What the signed Ledger says, read from the volume."""
    problems, entries = ledger.check_folder(folder, state=True)
    told = ledger.replay(entries)
    jobs = {k[3:-len(".state")]: v for k, v in told.items() if k.startswith("job") and k.endswith(".state")}
    decide = {i: [d[x] for x in ("job", "kind", "effect", "desktop", "owner", "title")]
              for i, d in told.get("board.decide", {}).items()}
    try:
        with open(os.path.join(folder, "world", "buzz.json")) as f:
            messages = len(json.load(f))
    except OSError:
        messages = 0
    return {"problems": problems, "jobs": jobs, "decide": decide, "messages": messages,
            "hashes": [events.Ledger._hash(e) for e in entries],
            "used": sorted({e["data"]["id"] for e in entries if e["type"] == "decision.needed"}),
            "events": sum(e["type"] != ledger.STATE for e in entries)}

def counts(d):
    return {"jobs": len(d["jobs"]), "by_state": dict(collections.Counter(d["jobs"].values())),
            "open_decide": len(d["decide"]), "ledger_entries": len(d["hashes"]), "events": d["events"],
            "messages": d["messages"], "chain": "verified" if not d["problems"] else d["problems"][0]}

def main(argv):
    base, folder, token = local(argv[1]) if argv[0] == "local" else stack()
    phase = argv[-1]
    lena = token("lena")
    say = lambda text, tok=lena: call(base + "/say", tok, {"text": text})
    state = lambda: call(base + "/state", lena)[1]
    said = lambda: say("show status")[1].get("said", "")
    results = []
    def check(name, ok, seen=""):
        results.append(bool(ok))
        print("%s %s %s" % ("PASS" if ok else "FAIL", name, seen), file=sys.stderr)
    by_kind = lambda kind: [i for i, d in disk(folder)["decide"].items() if d[1] == kind]
    def run_to_holds():
        say(core.load_story(os.environ.get("AURORA_STORY") or None)["request"])
        say("approve the start")
        for i in by_kind("worker"):              # outside the job's scope: a plain no, the job goes on
            say("deny " + i)

    if phase == "before":
        if disk(folder)["jobs"]:
            sys.exit("needs a fresh ledger volume")
        run_to_holds()                           # J1: finished
        for i in by_kind("effect"):
            say("deny " + i)
        say("approve the send")
        say(core.load_story(os.environ.get("AURORA_STORY") or None)["request"])
        stopped = by_kind("start")               # J2: refused before it started
        for i in stopped:
            say("deny " + i)
        run_to_holds()                           # J3: held, waiting for a person
        d, st = disk(folder), state()
        check("J1 done, J2 cancelled, J3 held", d["jobs"] == {"J1": "done", "J2": "cancelled", "J3": "held"}, d["jobs"])
        check("J3 has open Decide items", by_kind("send"), sorted(d["decide"]))
        print(json.dumps({"disk": d, "status": said(), "open": st["open"], "stopped": stopped, "token": lena,
                          "counts": counts(d), "ok": all(results)}))
    else:
        a = json.load(sys.stdin)
        was = a["disk"]
        d, st = disk(folder), state()
        n = len(was["hashes"])
        check("R1 the ledger still holds every entry seen before the restart", d["hashes"][:n] == was["hashes"],
              "%d before, %d now" % (n, len(d["hashes"])))
        check("R2 the chain and state verify", not d["problems"] and st.get("chain_ok"), d["problems"][:1])
        check("R3 jobs are unchanged, on disk and in the running process",
              d["jobs"] == was["jobs"] and said().split(" | ")[0] == a["status"].split(" | ")[0], d["jobs"])
        check("R4 open Decide items are unchanged, on disk and in the running process",
              d["decide"] == was["decide"] and st.get("open") == a["open"], sorted(d["decide"]))
        check("R5 group messages are unchanged, on disk and in the running process",
              d["messages"] == was["messages"] == st.get("sent"), (d["messages"], st.get("sent")))
        print("COUNTS before-down " + json.dumps(a["counts"]), file=sys.stderr)
        print("COUNTS after-up    " + json.dumps(counts(d)), file=sys.stderr)
        check("R6 a sign-in made before the restart still works", call(base + "/state", a["token"])[0] == 200
              if argv[0] != "local" else True, "not run in local mode" if argv[0] == "local" else "")
        send = next((i for i, x in was["decide"].items() if x[1] == "send"), "D0")
        for i, x in was["decide"].items():
            if x[1] == "effect":
                say("deny " + i)
        before = disk(folder)
        r = say("approve " + send, token("pete"))
        check("R7 a finance member cannot release the held plant job", r[0] in (403, 409)
              and disk(folder)["jobs"].get("J3") == "held" and disk(folder)["messages"] == before["messages"], r)
        old = (a["stopped"] or ["D0"])[0]
        r = say("approve " + old)
        check("R8 a job refused before the restart cannot be approved after it", r[0] == 409
              and disk(folder)["jobs"].get("J2") == "cancelled", r)
        r = say("approve " + send)
        e = disk(folder)
        check("R9 the held job completes when approved after the restart", r[0] == 200 and e["jobs"].get("J3") == "done"
              and e["messages"] == before["messages"] + 1, (r[0], e["jobs"].get("J3"), e["messages"]))
        r = say("approve " + send)
        check("R10 the same yes cannot be used twice", r[0] == 409 and disk(folder)["messages"] == e["messages"], r)
        e = disk(folder)
        check("R11 the chain verifies after the job, on the same history",
              not e["problems"] and e["hashes"][:n] == was["hashes"], e["problems"][:1])
        print("COUNTS after-approve " + json.dumps(counts(e)), file=sys.stderr)
        say(core.load_story(os.environ.get("AURORA_STORY") or None)["request"])      # a new job, J4
        new = by_kind("start")
        r = say("approve " + send)
        check("R12 a new hold gets a new number, so an old yes cannot release it",
              new and not set(new) & set(was["used"]) and r[0] == 409 and disk(folder)["jobs"].get("J4") == "queued",
              (new, r[0], disk(folder)["jobs"].get("J4")))
        print("%d of %d passed" % (sum(results), len(results)), file=sys.stderr)
    sys.exit(0 if all(results) else 1)

if __name__ == "__main__":
    main(sys.argv[1:])
