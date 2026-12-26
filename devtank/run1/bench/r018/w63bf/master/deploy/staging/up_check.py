"""Run inside the slice service: a real Keycloak sign-in, the story, and three refusals.
docker compose -p P -f deploy/compose.yaml --env-file deploy/.env exec -T -e PW=<STAGING_PASSWORD> slice python deploy/staging/up_check.py"""
import json, os, sys, urllib.error, urllib.parse, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_slice import core
import keycloak

def token(user):
    form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora",
                                   "username": user, "password": os.environ["PW"]}).encode()
    with urllib.request.urlopen(keycloak.ISSUER + "/protocol/openid-connect/token", form, timeout=10) as r:
        return json.load(r)["access_token"]

def call(url, tok, body=None):
    req = urllib.request.Request(url, body and json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)

lena, pete = token("lena"), token("pete")
S, C = "http://127.0.0.1:8765", "http://contracts:8700/whoami"
results = []
def check(name, ok, seen):
    results.append(ok)
    print("%s %s %s" % ("PASS" if ok else "FAIL", name, seen))
who = call(C, lena)
check("contracts reads a real token", who == (200, {"id": "lena", "role": "Member", "desktops": ["plant"]}), who)
head, sig = lena.rsplit(".", 1)
bad = call(C, head + "." + ("A" if sig[0] != "A" else "B") + sig[1:])
check("a changed signature is refused", bad[0] == 401, bad)
# the group and the budget are held by the safety gate: nothing changes until an admin approves, once
ada = token("ada")
for desk in ("plant", "finance"):
    st = call(S + "/state?desktop=" + desk, ada)[1]
    held = [i for i, d in st["decide"].items() if d["title"].startswith("Set up the private group")]
    for i in held:                                  # a later run finds the group already made
        who = lena if desk == "plant" else pete
        no = call(S + "/decide", who, {"id": i, "decision": "approve", "desktop": desk})
        check("%s group: a member cannot approve it" % desk, no == (409, {"error": "this person may not approve it"}), no)
        yes = {"id": i, "decision": "approve", "desktop": desk}
        first, again = call(S + "/decide", ada, yes), call(S + "/decide", ada, yes)
        check("%s group: an admin approves it once" % desk,
              first[0] == 200 and again == (409, {"error": "nothing to decide"}), (first[0], again))
before = call(S + "/state", lena)[1]["sent"]        # a second run on the same ledger still passes
for i in call(S + "/state", lena)[1]["open"]:
    call(S + "/decide", lena, {"id": i, "decision": "deny"})
for sentence in (core.load_story()["request"], "approve the start", "approve the send"):
    r = call(S + "/say", lena, {"text": sentence})
    check("lena says: " + sentence[:30], r[0] == 200, r)
st = call(S + "/state", lena)[1]
check("job done, one message, chain ok", (st["job"]["state"], st["sent"], st["chain_ok"]) == ("done", before + 1, True),
      (st["job"]["state"], st["sent"], st["chain_ok"]))
other = call(S + "/state?desktop=plant", pete)
check("a finance member cannot read plant", other[0] == 403, other)
with urllib.request.urlopen("http://model:11434/health", timeout=10) as r:
    m = json.load(r)
check("model service ready", m["ready"], m)
try:                                    # Buzz's development shortcut (a bare public key) must be off
    urllib.request.urlopen(urllib.request.Request("http://buzz:3000/query", b"[{}]",
                           {"Content-Type": "application/json", "X-Pubkey": "ab" * 32}), timeout=10)
    code = 200
except urllib.error.HTTPError as e:
    code = e.code
check("Buzz refuses an unsigned caller", code == 401, code)
print("%d of %d passed" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
