"""Run inside the slice service (smoke.sh does it): who may release a held item on the running stack.
On each desktop every held item meets a same-desktop Member who did not ask, a same-desktop Viewer, and
the other desktop's Admin, who try approve and deny at both doors (/decide and /say). Each must be
refused for that reason and change nothing. Then the desktop's own Admin approves or denies it.
The last line is PROBE-END."""
import sys, time
sys.path[:0] = ["/app", "/app/deploy/staging"]
import live_check
from live_check import USER, approve, call, check, clear, need, relay, say, start, state

MEMBER = {"plant": "mara", "finance": "fred"}
VIEWER = {"plant": "vic", "finance": "val"}
ADMIN = {"plant": "paul", "finance": "ina"}
OTHER = {"plant": "finance", "finance": "plant"}
tally = {}                              # (desktop, who, door, decision, code) -> attempts

_fresh, _kept = live_check.token, {}

def _token(user):
    """One sign-in per person per minute: several hundred password hashes would be most of the run."""
    if user not in _kept or time.time() - _kept[user][0] > 60:
        _kept[user] = (time.time(), _fresh(user))
    return _kept[user][1]

live_check.token = _token

def count(*key):
    tally[key] = tally.get(key, 0) + 1

def snapshot(d):
    st = state(d)
    return (st["open"], st["jobs"], st["sent"], st["entries"], len(relay(d)[1]))

def probe(d):
    """One held item: 12 attempts by people who may not decide it. Nothing may move."""
    item, = state(d)["open"]
    kind = state(d)["decide"][item]["kind"]
    before = snapshot(d)
    for who, user in (("member", MEMBER[d]), ("viewer", VIEWER[d]), ("other-admin", ADMIN[OTHER[d]])):
        for decision, sentence in (("approve", "approve the %s" % kind), ("deny", "deny")):
            for door, (code, out) in (("decide", call("/decide", user, {"id": item, "decision": decision, "desktop": d})),
                                      ("say", say(d, sentence, user))):
                why = "not on desktop %s" % d if who == "other-admin" else "this person may not"
                need(code == (403 if who == "other-admin" else 409) and why in out.get("error", ""),
                     (d, kind, user, door, decision, code, out))
                need(snapshot(d) == before, ("something moved", d, kind, user, door, decision, before, snapshot(d)))
                count(d, who, door, decision, code)
    return item

def admin(d, door, decision):
    item = probe(d)
    kind = state(d)["decide"][item]["kind"]
    if door == "decide":
        code, out = call("/decide", ADMIN[d], {"id": item, "decision": decision, "desktop": d})
    else:
        code, out = say(d, "approve the %s" % kind if decision == "approve" else "deny", ADMIN[d])
    need(code == 200 and item not in state(d)["open"], (d, ADMIN[d], door, decision, kind, code, out))
    count(d, "admin", door, decision, code)

def roles(d):
    mine = lambda who: sum(n for k, n in tally.items() if k[0] == d and (k[1] == "admin") == (who == "admin"))
    for door_a, plan in (("decide", ("approve", "approve")), ("say", ("deny",)), ("say", ("approve", "deny"))):
        clear(d)
        job, _ = start(d)
        sent = state(d)["sent"]
        for decision in plan:
            admin(d, door_a, decision)
        st = state(d)
        done = plan == ("approve", "approve")
        need(st["jobs"][job] == ("done" if done else "cancelled") and st["sent"] == sent + done and st["chain_ok"],
             (job, plan, st["jobs"][job], st["sent"], sent))
    return "%s: %d refused attempts changed nothing; %s accepted %d" % (d, mine("refused"), ADMIN[d], mine("admin"))

if __name__ == "__main__":
    for d in USER:
        check("same desktop needs the right role on %s" % d, lambda: roles(d))
    refused = {k: n for k, n in tally.items() if k[1] != "admin"}
    print("roles: refused %d (member %d, viewer %d, other-desktop admin %d), accepted %d (approve %d, deny %d)" % (
        sum(refused.values()), *(sum(n for k, n in refused.items() if k[1] == w)
                                 for w in ("member", "viewer", "other-admin")),
        sum(n for k, n in tally.items() if k[1] == "admin"),
        *(sum(n for k, n in tally.items() if k[1] == "admin" and k[3] == w) for w in ("approve", "deny"))))
    print("PROBE-END")
