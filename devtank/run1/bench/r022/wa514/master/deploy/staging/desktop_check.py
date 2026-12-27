"""Run inside the slice service. Desktops come from the realm groups: plant, finance, and a person's
own desktop hold jobs at the same moment and stay apart. With 'fourth', a desktop whose group was
made in Keycloak after the stack started (deploy/desktop_check.sh) does the same, with no code change.
PASS or FAIL per line; the last line is PROBE-END."""
import base64, json, os, sys, threading
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import buzz_live, call, check, core, need, token
from aurora_slice import desktops

# (user, desktop as that user says it, the admin who comes by and so asks for the group set-up)
# With the second-person setting on, a second admin, bo, says yes on a shared desktop. A personal desktop has one person, who says it.
THREE = [("lena", "plant", "ada"), ("pete", "finance", "ada"), ("lena", "personal", "lena")]
FOURTH = ("quinn", "quality", "quinn")

SECOND = os.environ.get("AURORA_SECOND_PERSON") == "on"

def state(user, d):
    code, out = call("/state?desktop=" + d, user)
    need(code == 200, (user, d, code, out))
    return out

def decide(user, d, item, what="approve"):
    return call("/decide", user, {"desktop": d, "id": item, "decision": what})

def ready(user, d, admin):
    """An admin comes by (that holds the group set-up), the yes is given, and old jobs are ended."""
    st = state(admin, d)
    for i in list(st["open"]):
        x = st["decide"][i]
        if x["job"] is None and x["title"].startswith("Set up the group"):
            if d != "personal" and SECOND:
                need(decide(admin, d, i)[0] == 409, (d, "the asker's own yes was taken"))
            need(decide("bo" if SECOND and d != "personal" else admin, d, i)[0] == 200, (d, "group set-up"))
        elif x["job"]:
            decide(admin, d, i, "deny")
    story = desktops.story_for(state(user, d)["desktop"])
    return story

def messages(user, key, story):
    # Buzz knows a person by their Keycloak subject, which for a user added by hand is not the user name
    user = json.loads(base64.urlsafe_b64decode(token(user).split(".")[1] + "=="))["sub"]
    b = buzz_live.LiveBuzz(namespace=key)
    code, out = b.post("/query", [{"#h": [b.channel(core.channel_of(story["group"]))], "kinds": [9]}], user)
    need(code == 200, (key, code, out))
    return len(out)

def together(fns):
    got = [None] * len(fns)
    ts = [threading.Thread(target=lambda i=i, f=f: got.__setitem__(i, f())) for i, f in enumerate(fns)]
    [t.start() for t in ts]; [t.join() for t in ts]
    return got

def jobs_at_once(seats):
    def run():
        stories = [ready(u, d, a) for u, d, a in seats]
        keys = [state(u, d)["desktop"] for u, d, _a in seats]
        need(len(set(keys)) == len(seats), keys)
        before = [messages(u, k, s) for (u, _d, _a), k, s in zip(seats, keys, stories)]
        out = together([lambda u=u, d=d, s=s: call("/say", u, {"desktop": d, "text": s["request"]})
                        for (u, d, _a), s in zip(seats, stories)])
        need([c for c, _ in out] == [200] * len(seats), out)
        for _round in ("start", "send"):
            open_ = [state(u, d) for u, d, _a in seats]
            need(all(len(s["open"]) == 1 and s["job"]["state"] in ("queued", "held") for s in open_),
                 [(s["desktop"], s["open"], s["job"]) for s in open_])        # every job open at once
            out = together([lambda u=u, d=d, i=s["open"][0]: decide(u, d, i)
                            for (u, d, _a), s in zip(seats, open_)])
            need([c for c, _ in out] == [200] * len(seats), out)
        done = [state(u, d) for u, d, _a in seats]
        need(all(s["job"]["state"] == "done" and s["chain_ok"] for s in done), [s["job"] for s in done])
        for (u, d, _a), k, s, n, st in zip(seats, keys, stories, before, done):
            need(messages(u, k, s) == n + 1, (d, "one new message", n))
            need({e["desktop"] for e in st["events"]} <= {k, "workspace"}, (d, "foreign events"))
        return "%d jobs open at once on %s, all done, one new relay message each" % (
            len(seats), ", ".join(d for _u, d, _a in seats))
    return run

def apart():
    """Nobody else reaches a desktop: not a member of another one, not the workspace Admin."""
    mine = state("lena", "personal")["desktop"]
    plant = state("lena", "plant")["desktop"]
    tries = [("pete", mine), ("ada", mine), ("mo", mine), ("pete", plant)]
    for u, d in tries:
        code, out = call("/state?desktop=" + d, u)
        need(code == 403 and set(out) == {"error"}, (u, "reads", d, code))
        for path, body in (("/say", {"text": "status"}), ("/decide", {"id": "D1", "decision": "approve"}),
                           ("/budget", {"amount": 1})):
            code, out = call(path, u, dict(body, desktop=d))
            need(code == 403, (u, path, d, code, out))
    need(state("ada", "personal")["desktop"] != mine, "two people share a personal desktop")
    need(call("/state?desktop=personal", "vic")[0] == 403, "a viewer has a personal desktop")
    return "%d calls refused with 403" % (4 * len(tries) + 1)

if __name__ == "__main__":
    if sys.argv[1:] == ["fourth"]:
        check("a desktop added in Keycloak while the stack runs works with no code change",
              jobs_at_once([FOURTH] + THREE))
        check("the new desktop is closed to the others",
              lambda: need(all(call("/state?desktop=quality", u)[0] == 403 for u in ("lena", "pete", "ada")),
                           "reachable") or "lena, pete, and ada get 403")
    else:
        check("three desktops from realm groups and the token, three jobs at once", jobs_at_once(THREE))
        check("each desktop, the personal one too, is closed to everyone else", apart)
    print("PROBE-END")
