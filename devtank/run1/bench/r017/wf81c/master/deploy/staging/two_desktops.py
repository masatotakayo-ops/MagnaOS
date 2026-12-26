"""Two users, two desktops, two jobs at once, on the running staging stack. Run inside the slice service:
  python deploy/staging/two_desktops.py start    (both ask at the same time; refusals while both wait)
  python deploy/staging/two_desktops.py finish   (both approve at the same time; isolation after)
Needs PW=<STAGING_PASSWORD>. A second run on the same Ledgers must pass too."""
import json, sys, threading, urllib.error, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_slice import core, verify
import up_check_lib as lib

PLANT, FIN = "http://127.0.0.1:8765", "http://127.0.0.1:8766"
MARKS = {"plant": ("SolderCo", "line3_shipment", "Plant leads", "lena"),
         "finance": ("PaperCo", "invoice_paper", "Finance office", "pete")}
FOLDER = {"plant": "/data/ledger", "finance": "/data/ledger-finance"}
results = []

def check(name, ok, seen=""):
    results.append(ok)
    print("%s %s %s" % ("PASS" if ok else "FAIL", name, str(seen)[:230]))

def clean(value, desktop):
    """Nothing of that desktop is in this value."""
    text = json.dumps(value)
    return [m for m in MARKS[desktop] if m in text]

def both(*calls):
    """Release the calls together and return their answers in order."""
    gate, out = threading.Barrier(len(calls)), [None] * len(calls)
    def go(i, c):
        gate.wait()
        out[i] = lib.call(*c)
    ts = [threading.Thread(target=go, args=(i, c)) for i, c in enumerate(calls)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    return out

def say(door, tok, text):
    return (door + "/say", tok, {"text": text})

def shut_out(who, tok, door, desktop):
    """Every way in at the other desktop's door: page, state, ask, decide, say."""
    seen = [lib.call(door + "/", tok, raw=True), lib.call(door + "/state", tok),
            lib.call(door + "/ask", tok, {"text": "show me"}),
            lib.call(door + "/decide", tok, {"id": "D1", "decision": "approve"}),
            lib.call(*say(door, tok, "approve the start")), lib.call(*say(door, tok, "approve the send")),
            lib.call(*say(door, tok, "show status"))]
    codes = [c for c, _ in seen]
    check("%s is refused all 7 calls at the %s door, with nothing of it in the answers" % (who, desktop),
          codes == [403] * 7 and not clean(seen, desktop), (codes, clean(seen, desktop)))

def state(door, tok):
    return lib.call(door + "/state", tok)

def start():
    t = {u: lib.token(u) for u in ("lena", "pete", "mara", "ina")}
    fin = json.load(open("/app/deploy/staging/finance/story.json"))["request"]
    a, b = both(say(PLANT, t["lena"], core.load_story()["request"]), say(FIN, t["pete"], fin))
    check("two users ask at the same time", (a[0], b[0]) == (200, 200), (a, b))
    p, f = state(PLANT, t["lena"])[1], state(FIN, t["pete"])[1]
    check("both jobs wait at once, one Decide item each",
          len(p["open"]) == len(f["open"]) == 1 and p["job"]["state"] == f["job"]["state"] == "queued",
          (p["job"], p["open"], f["job"], f["open"]))
    shut_out("pete", t["pete"], PLANT, "plant")
    shut_out("lena", t["lena"], FIN, "finance")
    shut_out("ina (finance Admin)", t["ina"], PLANT, "plant")
    head, sig = t["lena"].rsplit(".", 1)
    forged = lib.call(PLANT + "/state", head + "." + ("A" if sig[0] != "A" else "B") + sig[1:])
    check("a changed signature is refused", forged[0] == 401, forged)
    r = lib.call(*say(PLANT, t["mara"], "approve the start"))
    after = state(PLANT, t["mara"])[1]
    check("mara (same desktop, not the asker) sees the hold but cannot approve it",
          r[0] == 409 and "may not" in r[1]["error"] and after["open"] == p["open"], (r, after["open"]))
    r = lib.call(*say(FIN, t["ina"], "turn on air-gapped mode"))
    check("a workspace setting cannot be changed through one desktop", r[0] == 409 and "workspace" in r[1]["error"], r)

def finish():
    t = {u: lib.token(u) for u in ("lena", "pete", "ina")}
    p, f = state(PLANT, t["lena"])[1], state(FIN, t["pete"])[1]
    check("both held jobs are there before approval",
          len(p["open"]) == len(f["open"]) == 1 and p["job"]["state"] == f["job"]["state"] == "queued",
          (p["job"], p["open"], f["job"], f["open"]))
    sent = (p["sent"], f["sent"])
    a, b = both(say(PLANT, t["lena"], "approve the start"), say(FIN, t["ina"], "approve the start"))
    check("lena and ina (finance Admin) approve the starts at the same time", (a[0], b[0]) == (200, 200), (a, b))
    a, b = both(say(PLANT, t["lena"], "approve the send"), say(FIN, t["pete"], "approve the send"))
    check("lena and pete approve the sends at the same time", (a[0], b[0]) == (200, 200), (a, b))
    for door, user, desk, other, before in ((PLANT, "lena", "plant", "finance", sent[0]),
                                           (FIN, "pete", "finance", "plant", sent[1])):
        code, st = state(door, t[user])
        check("%s job done, one new message, chain ok" % desk,
              (st["job"]["state"], st["sent"], st["chain_ok"], st["open"]) == ("done", before + 1, True, []),
              (st["job"]["state"], st["sent"], st["chain_ok"], st["open"]))
        decided = [e for e in st["events"] if e["type"].startswith("decision.")]
        check("%s sees its own Ledger and Decide events and none of %s" % (desk, other),
              bool(decided) and not clean(st, other), (len(st["events"]), len(decided), clean(st, other)))
        status = lib.call(*say(door, t[user], "show status"))
        check("%s status names nothing of %s" % (desk, other), status[0] == 200 and not clean(status, other), status)
        with open(FOLDER[desk] + "/ledger.jsonl") as fh:
            lines = fh.read()
        own = [m for m in MARKS[desk] if m in lines]
        foreign = [m for m in MARKS[other] if m in lines]
        check("%s Ledger file verifies and holds nothing of %s" % (desk, other),
              verify.main([FOLDER[desk]]) == 0 and own and not foreign,
              ("%d lines" % lines.count("\n"), "own", own, "foreign", foreign))

{"start": start, "finish": finish}[sys.argv[1]]()
print("%d of %d passed" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
