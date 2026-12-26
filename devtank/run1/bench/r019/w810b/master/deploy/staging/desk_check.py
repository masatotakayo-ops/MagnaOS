"""Run inside the slice service: desktops are the realm's groups plus one personal desktop each.
  python deploy/staging/desk_check.py            three jobs at once, isolation, and a fourth desktop
  python deploy/staging/desk_check.py hold       hold a job on ~lena and quality (restart the slice next)
  python deploy/staging/desk_check.py finish     both came back; approve them
Needs PW (staging password) and, for the fourth desktop, KCPW (Keycloak admin password)."""
import json, os, sys, threading, urllib.error, urllib.parse, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_slice import buzz_live
import keycloak
import live_check as live
from live_check import call, check, need

KC = "http://keycloak:8080"
PERSONAL = "only for its own person"

def state(d, user):
    code, out = call("/state?desktop=" + urllib.parse.quote(d), user)
    need(code == 200, (d, user, code, out))
    return out

def decide(d, user, item, answer="approve"):
    return call("/decide", user, {"id": item, "decision": answer, "desktop": d})

def ready(d, user, admin):
    """Open the desktop, approve its Buzz group if it still waits, and end any job left open."""
    st = state(d, user)
    for i in list(st["open"]):
        ok = st["decide"][i]["job"] is None
        code, out = decide(d, admin if ok else user, i, "approve" if ok else "deny")
        need(code == 200, (d, i, code, out))

def request(d):
    group = "My notes" if d.startswith("~") else d.capitalize() + " leads"
    name = "finance_payments" if d == "finance" else "line3_shipment"
    with_whom = "LedgerCo" if d == "finance" else "SolderCo"
    return "Chase the delayed shipment in %s.json with %s and tell %s" % (name, with_whom, group)

def ask(d, user):
    code, out = call("/say", user, {"text": request(d), "desktop": d})
    need(code == 200, (d, "ask", code, out))
    st = state(d, user)
    need(len(st["open"]) == 1 and st["job"]["state"] in ("queued", "held"), (d, st["job"], st["open"]))
    return st["job"]["id"], st["open"][0]

def finish(d, user):
    for _ in range(3):
        st = state(d, user)
        if st["job"]["state"] == "done":
            return st
        code, out = decide(d, user, st["open"][0])
        need(code == 200, (d, code, out))
    st = state(d, user)
    need(st["job"]["state"] == "done", (d, st["job"]))
    return st

def relay_messages(d, user):
    """What the real relay holds for this desktop's group, asked as its person."""
    buzz = buzz_live.LiveBuzz(namespace=d)
    cid = buzz.channel("my-notes" if d.startswith("~") else d + "-leads")
    code, out = buzz.post("/query", [{"#h": [cid], "kinds": [9], "limit": 500}], user)
    need(code == 200, (d, "relay", code, out))
    return len(out)

def refused(user, d, why, item="d1"):
    """All four ways in are 403, and each says which rule refused."""
    q = "?desktop=" + urllib.parse.quote(d)
    for code, out in (call("/state" + q, user), decide(d, user, item),
                      call("/say", user, {"text": "show status", "desktop": d}),
                      call("/budget", user, {"amount": 1, "desktop": d})):
        need(code == 403 and why in out.get("error", ""), (user, d, code, out))

THREE = [("plant", "lena", "ada"), ("finance", "pete", "ada"), ("~lena", "lena", "lena")]

def three_at_once():
    for d, u, a in THREE:
        ready(d, u, a)
    was = {d: relay_messages(d, u) for d, u, _a in THREE}
    got, errors = {}, []
    def one(d, u):
        try:
            got[d] = ask(d, u)
        except Exception as e:
            errors.append(e)
    ts = [threading.Thread(target=one, args=(d, u)) for d, u, _a in THREE]
    [t.start() for t in ts]; [t.join() for t in ts]
    need(not errors and len(got) == 3, errors)
    held = {d: state(d, u) for d, u, _a in THREE}                 # read after all three are open
    need(all(len(s["open"]) == 1 and s["job"]["state"] != "done" for s in held.values()), held)
    for d, s in held.items():
        need({e["desktop"] for e in s["events"]} <= {d, "workspace"}, (d, "foreign events"))
    for d, u, _a in THREE:
        finish(d, u)
    now = {d: relay_messages(d, u) for d, u, _a in THREE}
    need({d: now[d] - was[d] for d in was} == {d: 1 for d in was}, (was, now))
    return "3 jobs open together, 3 done, 1 relay message each: %s" % now

def personal_is_private(users):
    for u in users:
        refused(u, "~lena", PERSONAL)
    need("~lena" not in json.dumps(call("/desktops", "ada")[1]), "listed for another")
    return "%s refused on ~lena, 4 routes each" % ", ".join(users)

def admin_of_own_desktop_only():
    ready("~lena", "lena", "lena")
    code, out = call("/budget", "lena", {"amount": 500, "desktop": "~lena"})
    need(code == 200, (code, out))
    code, _ = decide("~lena", "lena", out["held"])
    need(code == 200 and state("~lena", "lena")["budget"]["limit"] == 500, state("~lena", "lena")["budget"])
    code, out = call("/budget", "lena", {"amount": 500, "desktop": "plant"})
    need(code == 409 and "may not access" in out["error"], (code, out))
    return "lena sets her own budget, and on plant a Member may not"

# ---- the fourth desktop: made in Keycloak while the service runs
def kc(method, path, body=None, token=None):
    req = urllib.request.Request(KC + path, None if body is None else json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "Authorization": "Bearer " + token}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")

def make_fourth():
    form = urllib.parse.urlencode({"grant_type": "password", "client_id": "admin-cli", "username": "admin",
                                   "password": os.environ["KCPW"]}).encode()
    with urllib.request.urlopen(KC + "/realms/master/protocol/openid-connect/token", form, timeout=30) as r:
        t = json.load(r)["access_token"]
    R = "/admin/realms/aurora"
    need(kc("POST", R + "/groups", {"name": "quality"}, t)[0] in (201, 409), "group")
    gid = next(g["id"] for g in kc("GET", R + "/groups", None, t)[1] if g["name"] == "quality")
    for name, role in (("quinn", "Member"), ("olga", "Owner")):
        code, out = kc("POST", R + "/users", {"username": name, "enabled": True, "emailVerified": True,
                       "email": name + "@example.invalid", "firstName": name, "lastName": "Staging",
                       "credentials": [{"type": "password", "value": os.environ["PW"], "temporary": False}]}, t)
        need(code in (201, 409), (name, code, out))
        uid = kc("GET", R + "/users?exact=true&username=" + name, None, t)[1][0]["id"]
        rep = kc("GET", R + "/roles/" + role, None, t)[1]
        need(kc("POST", R + "/users/%s/role-mappings/realm" % uid, [rep], t)[0] == 204, "role")
        if name == "quinn":
            need(kc("PUT", R + "/users/%s/groups/%s" % (uid, gid), None, t)[0] == 204, "join")
    uid = kc("GET", R + "/users?exact=true&username=ada", None, t)[1][0]["id"]
    need(kc("PUT", R + "/users/%s/groups/%s" % (uid, gid), None, t)[0] == 204, "ada joins")

def fourth_desktop():
    born = open("/proc/1/stat").read().split()[21]
    need(not os.path.exists("/data/quality") or os.environ.get("AGAIN"), "quality already exists")
    make_fourth()
    mine = call("/desktops", "quinn")[1]["desktops"]
    need(len(mine) == 2 and mine[0] == "quality" and mine[1].startswith("~"), mine)
    ready("quality", "quinn", "ada")
    sub = mine[1][1:]                       # Buzz keys a person by token subject, not user name
    was = relay_messages("quality", sub)
    ask("quality", "quinn")
    finish("quality", "quinn")
    now = relay_messages("quality", sub)
    need(now == was + 1, ("relay", was, now))
    refused("lena", "quality", "not on desktop quality")
    refused("olga", "~lena", PERSONAL)                     # not even an Owner
    refused("quinn", "~lena", PERSONAL)
    need(open("/proc/1/stat").read().split()[21] == born, "the service restarted")
    return "realm group quality: quinn's job done, 1 relay message, lena refused, Owner olga refused on ~lena"

PAIR = [("~lena", "lena", "lena"), ("quality", "quinn", "ada")]

def hold():
    for d, u, a in PAIR:
        ready(d, u, a)
        ask(d, u)
    return "a job is held on ~lena and on quality"

def came_back():
    for d, u, _a in PAIR:
        st = state(d, u)
        need(len(st["open"]) == 1 and st["chain_ok"], (d, st["open"]))
        finish(d, u)
    need(state("~lena", "lena")["budget"]["limit"] == 500, "her budget was lost")
    return "both held jobs and the personal budget came back, then done"

if __name__ == "__main__":
    mode = sys.argv[1:] or ["all"]
    if mode == ["all"]:
        check("three desktops hold jobs at once, one of them personal", three_at_once)
        check("a personal desktop opens for nobody else", lambda: personal_is_private(["pete", "ada", "mo", "vic"]))
        check("the person is admin on their own desktop only", admin_of_own_desktop_only)
        check("a fourth desktop from a new realm group, no restart", fourth_desktop)
    elif mode == ["hold"]:
        check("hold before the restart", hold)
    else:
        check("after the restart", came_back)
    print("PROBE-END")
