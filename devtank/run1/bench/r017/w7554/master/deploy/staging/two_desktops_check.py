"""Two users, two desktops, two jobs at once: isolation, who may approve, and overlap.
In the slice container (real Keycloak): exec -T -e PW=<STAGING_PASSWORD> slice python deploy/staging/two_desktops_check.py
Without Docker (mock realm, same checks): python deploy/staging/two_desktops_check.py --local
The expected answers below were written before the first run. Prints PASS or FAIL per check."""
import json, os, sys, tempfile, threading, time, urllib.error, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT, ROOT + "/deploy/staging"]
from aurora_slice import core, workspace
from aurora_contracts import identity

USERS = {"lena": ("Member", ["plant"]), "pete": ("Member", ["finance"]), "mia": ("Member", ["plant"]),
         "ada": ("Admin", ["plant"]), "frank": ("Admin", ["finance"]), "vera": ("Viewer", ["plant"]),
         "olga": ("Owner", [])}
STORY = {"plant": core.load_story(), "finance": core.load_story(ROOT + "/deploy/staging/finance/story.json")}
ASK = {d: s["request"] for d, s in STORY.items()}
OWNER_OF = {"plant": "lena", "finance": "pete"}
# strings that belong to one desktop only (no short hex-like words: they would match signatures)
MARKS = {"plant": ["SolderCo", "Plant leads", "plant-leads", "line3", "solder paste", "lena"],
         "finance": ["PaperWorks", "Finance leads", "finance-leads", "q4_invoice", "audit paper", "pete"]}
ENDED = ("done", "failed", "cancelled")

LOCAL = "--local" in sys.argv
if LOCAL:
    from aurora_slice import mocks
    realm = mocks.MockRealm()
    keys = identity.load_jwks(realm.jwks, {identity.thumbprint(k) for k in realm.jwks["keys"]})
    LEDGER = tempfile.mkdtemp(prefix="two-desks-")
    srv = workspace.make(0, realm, keys, list(STORY.values()), LEDGER)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    BASE = "http://127.0.0.1:%d" % srv.server_port
    def token(u):
        return realm.token(u, role=USERS[u][0], desktops=USERS[u][1], now=time.time())
else:
    import keycloak
    BASE, LEDGER = "http://127.0.0.1:8765", "/data/ledger"
    def token(u):
        form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora", "username": u,
                                       "password": os.environ["PW"]}).encode()
        with urllib.request.urlopen(keycloak.ISSUER + "/protocol/openid-connect/token", form, timeout=15) as r:
            return json.load(r)["access_token"]

TOK = {u: token(u) for u in USERS}
results, spans = [], []

def check(name, ok, seen=""):
    results.append(bool(ok))
    print("%s %s %s" % ("PASS" if ok else "FAIL", name, "" if ok else str(seen)[:300]))

def call(user, path, body=None):
    req = urllib.request.Request(BASE + path, None if body is None else json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + TOK[user], "Content-Type": "application/json"})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            code, out = r.status, json.load(r)
    except urllib.error.HTTPError as e:
        code, out = e.code, json.load(e)
    spans.append((user, path, t0, time.monotonic()))
    return code, out

def leaks(obj, desktop):
    """Which of desktop's strings show up in this answer."""
    text = json.dumps(obj)
    return [m for m in MARKS[desktop] if m in text]

def state(user, d=None):
    return call(user, "/state" + ("?desktop=" + d if d else ""))

def snapshot(d):
    s = state("olga", d)[1]
    return s["job"] and (s["job"]["id"], s["job"]["state"]), s["open"], s["sent"], len(s["events"])

def role_matrix(d, what, refused, allowed):
    """Every user in refused tries approve and deny on d's held item; then allowed approves it."""
    other = "finance" if d == "plant" else "plant"
    items = state(OWNER_OF[d])[1]["open"]
    check("%s %s: one held item" % (d, what), len(items) == 1, items)
    item, before = items[0], snapshot(d)
    for user, want in refused:
        for decision in ("approve", "deny"):
            code, out = call(user, "/decide", {"desktop": d, "id": item, "decision": decision})
            check("%s %s: %s may not %s (%d)" % (d, what, user, decision, want), code == want, (code, out))
    now = snapshot(d)
    check("%s %s: still held after %d refusals" % (d, what, 2 * len(refused)),
          now[:3] == before[:3] and now[1] == [item], (before[:3], now[:3]))
    code, out = call(allowed, "/decide", {"desktop": d, "id": item, "decision": "approve"})
    check("%s %s: %s may approve" % (d, what, allowed), code == 200, (code, out))

# 1. both jobs open at once
sent0 = {d: state("olga", d)[1]["sent"] for d in STORY}
for d in STORY:
    code, out = call(OWNER_OF[d], "/say", {"text": ASK[d]})
    check("%s asks on %s" % (OWNER_OF[d], d), code == 200, (code, out))
jobs = {d: state(OWNER_OF[d])[1] for d in STORY}
check("both jobs open and held at the same time",
      all(s["job"]["state"] not in ENDED and len(s["open"]) == 1 for s in jobs.values()),
      {d: (s["job"], s["open"]) for d, s in jobs.items()})

# 2. neither user sees or reaches the other's job, Ledger entries, or Decide items
for d, other in (("plant", "finance"), ("finance", "plant")):
    me = OWNER_OF[d]
    item = state(OWNER_OF[other])[1]["open"][0]
    before = snapshot(other)
    for label, got in (("state", state(me)), ("status", call(me, "/say", {"text": "show status"}))):
        check("%s: own %s shows nothing of %s" % (me, label, other), got[0] == 200 and not leaks(got[1], other),
              (got[0], leaks(got[1], other)))
    check("%s: own state does show own job" % me, leaks(state(me)[1], d), "no own marker")
    for label, got in (
            ("read state", state(me, other)),
            ("read status", call(me, "/say", {"desktop": other, "text": "show status"})),
            ("ask", call(me, "/ask", {"desktop": other, "text": ASK[other]})),
            ("approve", call(me, "/decide", {"desktop": other, "id": item, "decision": "approve"})),
            ("deny", call(me, "/decide", {"desktop": other, "id": item, "decision": "deny"}))):
        check("%s: %s of %s is 403 and tells nothing" % (me, label, other),
              got[0] == 403 and set(got[1]) == {"error"} and not leaks(got[1], other), got)
    ghost = state(me, "mars")
    check("%s: an unknown desktop answers like a forbidden one" % me,
          ghost[0] == 403 and ghost[1]["error"].replace("mars", other) == state(me, other)[1]["error"], ghost)
    got = call(me, "/say", {"text": ASK[other]})
    check("%s: %s's sentence on own desktop is refused" % (me, other), got[0] == 409, got)
    check("%s: %s unchanged after all attempts" % (me, other), snapshot(other) == before, (before, snapshot(other)))

# 3. only a role that covers the desktop approves. 403 = not on the desktop, 409 = on it but not allowed
role_matrix("plant", "start", [("pete", 403), ("frank", 403), ("mia", 409), ("vera", 409)], "lena")
role_matrix("finance", "start", [("lena", 403), ("ada", 403), ("mia", 403), ("vera", 403)], "pete")
role_matrix("plant", "send", [("pete", 403), ("frank", 403), ("mia", 409), ("vera", 409)], "ada")
role_matrix("finance", "send", [("lena", 403), ("ada", 403), ("mia", 403), ("vera", 403)], "frank")
for d in STORY:
    s = state(OWNER_OF[d])[1]
    check("%s job done, one message, chain ok" % d,
          (s["job"]["state"], s["sent"] - sent0[d], s["chain_ok"]) == ("done", 1, True),
          (s["job"]["state"], s["sent"] - sent0[d], s["chain_ok"]))

# 4. the Owner sees both, must name a desktop to decide, and one setting reaches every desktop
code, out = call("olga", "/say", {"text": "show status"})
check("olga status covers both desktops", code == 200 and "plant:" in out["said"] and "finance:" in out["said"], out)
code, out = call("olga", "/decide", {"id": "D1", "decision": "approve"})
check("olga must name a desktop to decide", code == 409 and "name a desktop" in out["error"], (code, out))
for word, want in (("on", True), ("off", False)):
    code, out = call("olga", "/say", {"text": "turn %s air-gapped mode" % word})
    seen = {d: "air-gapped" in call(OWNER_OF[d], "/say", {"text": "show status"})[1]["said"] for d in STORY}
    check("olga turns %s air-gapped mode for both desktops" % word, code == 200 and seen == {d: want for d in STORY},
          (code, seen))

# 5. five rounds with both users working in parallel threads
ROUNDS, overlaps = 5, []
for n in range(ROUNDS):
    before = {d: state("olga", d)[1]["sent"] for d in STORY}
    gates, codes, spans[:] = [threading.Barrier(2, timeout=60) for _ in range(3)], {}, []
    def run(d):
        for gate, text in zip(gates, (ASK[d], "approve the start", "approve the send")):
            gate.wait()
            codes.setdefault(d, []).append(call(OWNER_OF[d], "/say", {"text": text}))
    threads = [threading.Thread(target=run, args=(d,)) for d in STORY]
    [t.start() for t in threads]; [t.join() for t in threads]
    overlaps.append(sum(1 for a in spans for b in spans if a[0] == "lena" and b[0] == "pete" and a[2] < b[3] and b[2] < a[3]))
    after = {d: state(OWNER_OF[d])[1] for d in STORY}
    good = all([c for c, _ in codes.get(d, [])] == [200, 200, 200] and after[d]["job"]["state"] == "done"
               and after[d]["sent"] - before[d] == 1 and after[d]["chain_ok"] for d in STORY)
    clean = not any(leaks([codes.get(d), after[d]], o) for d, o in (("plant", "finance"), ("finance", "plant")))
    check("parallel round %d: both done, one message each, no crossing" % (n + 1), good and clean,
          (codes, {d: (after[d]["job"], after[d]["sent"] - before[d]) for d in STORY}))
check("requests of the two users were in flight together", sum(overlaps) > 0, overlaps)
print("overlapping request pairs per round: %s" % overlaps)

if LOCAL:       # client overlap alone also happens on a serial server: hold one desktop's lock and ask the other
    done = threading.Event()
    with srv.space.locks["plant"]:
        t = threading.Thread(target=lambda: (state("pete"), done.set()), daemon=True)
        t.start()
        served = done.wait(10)
    t.join(30)
    check("finance is served while plant's desk is busy", served)

# 6. the signed Ledger files themselves
for d, other in (("plant", "finance"), ("finance", "plant")):
    with open(os.path.join(LEDGER, d, "ledger.jsonl")) as f:
        entries = [json.loads(line) for line in f]
    found = leaks(entries, other)
    check("%s Ledger file holds nothing of %s (%d entries)" % (d, other, len(entries)), not found, found)
    actors = {e["actor"] for e in entries}
    allowed = {u for u, (r, ds) in USERS.items() if d in ds or r == "Owner"} | {"aurora", "checker", "yield-analyst"}
    check("%s Ledger actors all belong to %s" % (d, d), actors <= allowed, actors - allowed)
    by = sorted({e["data"]["by"] for e in entries if e["type"] == "decision.done"})
    check("%s decisions given only by its people: %s" % (d, by), set(by) <= {OWNER_OF[d], "ada" if d == "plant" else "frank", "olga"}, by)
print("%d of %d passed" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
