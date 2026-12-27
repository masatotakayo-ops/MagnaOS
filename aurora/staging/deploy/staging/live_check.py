"""Run inside the slice service (smoke.sh does it): the running stack with real Keycloak, Buzz,
and LiveKit. Every line is PASS or FAIL; the last line is PROBE-END. It also passes on a second run.
  python deploy/staging/live_check.py            all checks
  python deploy/staging/live_check.py hold       leave one job held on each desktop (restart check)
  python deploy/staging/live_check.py finish     approve them and count again"""
import base64, hashlib, json, os, socket, sys, time, urllib.error, urllib.parse, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_slice import buzz_live, core, meeting
import keycloak

S, LK = "http://127.0.0.1:8765", "livekit:7880"
STORY = {"plant": "story.json", "finance": "story_finance.json"}
USER = {"plant": "lena", "finance": "pete"}
story = {d: core.load_story(os.path.join(core.CONFIG, f)) for d, f in STORY.items()}

def token(user):
    form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora",
                                   "username": user, "password": os.environ["PW"]}).encode()
    with urllib.request.urlopen(keycloak.ISSUER + "/protocol/openid-connect/token", form, timeout=20) as r:
        return json.load(r)["access_token"]

def call(path, user, body=None, base=S):
    req = urllib.request.Request(base + path, None if body is None else json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + token(user), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")

def state(d, user=None):
    return call("/state?desktop=" + d, user or USER[d])[1]

def say(d, text, user=None):
    return call("/say", user or USER[d], {"text": text, "desktop": d})

def need(ok, seen):
    if not ok:
        raise AssertionError(str(seen)[:300])

def check(name, fn):
    try:
        print("PASS  %s (%s)" % (name, fn()))
    except Exception as e:
        print("FAIL  %s: %s %s" % (name, type(e).__name__, str(e)[:300]))
    sys.stdout.flush()

def clear(d):
    """End any job an earlier run left open, so a check starts from a free desktop."""
    st = state(d)
    for i in list(st["open"]):
        if st["decide"][i]["job"]:               # a waiting access change is not a job
            call("/decide", "ada", {"id": i, "decision": "deny", "desktop": d})

def start(d):
    code, out = say(d, story[d]["request"])
    need(code == 200, (d, "ask", code, out))
    st = state(d)
    need(len(st["open"]) == 1, st["open"])
    return st["job"]["id"], st["open"][0]

def approve(d, item, user):
    return call("/decide", user, {"id": item, "decision": "approve", "desktop": d})

# ---- slot: two jobs at once, two users, two desktops
def two_jobs():
    import threading
    for d in STORY:
        clear(d)
    got = {}
    ts = [threading.Thread(target=lambda d=d: got.__setitem__(d, start(d))) for d in STORY]
    [t.start() for t in ts]; [t.join() for t in ts]
    need(sorted(got) == ["finance", "plant"], got)
    before = {d: state(d) for d in STORY}
    need(all(s["job"]["state"] in ("queued", "held") for s in before.values()), before)    # both open now
    refused = []
    for d, other in (("plant", "finance"), ("finance", "plant")):
        u = USER[other]
        code, out = call("/state?desktop=" + d, u)                       # job, Ledger, and Decide
        need(code == 403 and set(out) == {"error"}, (u, "reads", d, code, out))
        code, out = approve(d, got[d][1], u)
        need(code == 403, (u, "approves", d, code, out))
        code, out = call("/decide", u, {"id": got[d][1], "decision": "approve"})   # on their own desktop
        need(code == 409 or (code == 200 and got[d][1] == got[other][1]), ("cross id", code, out))
        refused.append("%s refused on %s" % (u, d))
        if code == 200:     # same item id on both desktops: it decided only their own job
            need(state(d)["job"]["state"] == before[d]["job"]["state"], "the other desktop moved")
    for d in STORY:
        mine = state(d)
        need({e["desktop"] for e in mine["events"]} <= {d, "workspace"}, "foreign events")
        need(story[{"plant": "finance", "finance": "plant"}[d]]["request"] not in json.dumps(mine), "foreign text")
    for d in STORY:
        for _ in range(3):
            st = state(d)
            if st["job"]["state"] == "done":
                break
            code, out = approve(d, st["open"][0], USER[d])
            need(code == 200, (d, code, out))
        need(state(d)["job"]["state"] == "done", state(d)["job"])
    return "; ".join(refused) + "; both jobs done, items %s" % {d: got[d][1] for d in got}

# ---- slot: the real relay
def relay(d):
    buzz = buzz_live.LiveBuzz(namespace=d)
    agent_pub = buzz.pubkey("yield-analyst")
    code, out = buzz.post("/query", [{"#h": [buzz.channel(core.channel_of(story[d]["group"]))], "kinds": [9]}],
                          USER[d])
    need(code == 200, (code, out))
    return agent_pub, out, buzz

def real_buzz():
    text = story["plant"]["message"].format(supplier="SolderCo", item="solder paste", line=3, days_late=4)
    agent, events, buzz = relay("plant")                       # read by the person, not by the agent
    mine = [e for e in events if e["pubkey"] == agent and e["content"] == text]
    need(mine, "the agent's message is not on the relay: %d events" % len(events))
    code, out = buzz.post("/query", [{"#h": [buzz.channel("plant-leads")], "kinds": [39002],
                                      "#d": [buzz.channel("plant-leads")]}], USER["plant"])
    code, out = buzz.post("/query", [{"kinds": [39002], "#d": [buzz.channel("plant-leads")]}], USER["plant"])
    roles = {t[1]: t[3] for e in out for t in e["tags"] if t[0] == "p" and len(t) > 3} if code == 200 else {}
    need(roles.get(agent) == "bot", ("members", code, out))
    outsider = buzz.post("/query", [{"#h": [buzz.channel("plant-leads")], "kinds": [9]}], "outsider")
    need(outsider[0] in (401, 403) or outsider[1] == [], ("an outsider reads", outsider))
    return "%d message(s) read back from a private stream, agent is bot, outsider gets %s" % (len(mine), outsider[0])

# ---- slot: an agent joins a LiveKit room
def join(tok):
    """A real signal join: WebSocket upgrade, then the first frame (the JoinResponse)."""
    host, port = LK.split(":")
    with socket.create_connection((host, int(port)), timeout=10) as s:
        s.sendall(("GET /rtc?access_token=%s&protocol=9&auto_subscribe=1 HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\n"
                   "Connection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n"
                   % (tok, LK, base64.b64encode(os.urandom(16)).decode())).encode())
        got = b""
        while b"\r\n\r\n" not in got:
            more = s.recv(4096)
            need(more, got)
            got += more
        head, _, rest = got.partition(b"\r\n\r\n")
        status = int(head.split()[1])
        if status == 101:
            while len(rest) < 120:
                more = s.recv(4096)
                if not more:
                    break
                rest += more
            key, _, secret = os.environ["LIVEKIT_KEYS"].partition(":")
            room = json.loads(base64.urlsafe_b64decode(tok.split(".")[1] + "=="))["video"]["room"]
            admin = meeting.token(key.strip(), secret.strip(), {"exp": int(time.time()) + 60,
                                  "video": {"roomAdmin": True, "room": room}})
            req = urllib.request.Request("http://%s/twirp/livekit.RoomService/ListParticipants" % LK,
                                         json.dumps({"room": room}).encode(),
                                         {"Authorization": "Bearer " + admin, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=10) as r:
                return status, rest, json.load(r).get("participants", [])
        return status, rest, []

def agent_joins():
    room = "plant-standup-%d" % time.time()
    code, out = call("/meeting/token", "lena", {"room": room, "desktop": "plant"})
    need(code == 200, (code, out))
    good = out["token"]
    status, frame, people = join(good)
    ids = [p["identity"] for p in people]
    need(status == 101 and b"agent:plant:yield-analyst" in frame and "agent:plant:yield-analyst" in ids,
         (status, ids))
    head, _, sig = good.rpartition(".")
    bad = join(head + "." + ("A" if sig[0] != "A" else "B") + sig[1:])[0]
    claims = json.loads(base64.urlsafe_b64decode(good.split(".")[1] + "=="))
    claims.pop("iss")
    forged = join(meeting.token("aurora", "x" * 48, claims))[0]
    need(bad == 401 and forged == 401, ("bad signature", bad, "wrong secret", forged))
    cross = call("/meeting/token", "pete", {"room": room, "desktop": "plant"})[0]
    need(cross == 403, ("pete gets a plant token", cross))
    return "101 and listed as %s; changed signature %d, wrong secret %d" % (ids, bad, forged)

# ---- slot: the budget follow-up
def lift(amount):
    """A budget change is held by the gate: the admin asks, then says yes in Decide."""
    code, out = call("/budget", "ada", {"amount": amount, "desktop": "plant"})
    need(code == 200 and out.get("held"), ("admin could not ask", code, out))
    need(approve("plant", out["held"], "bo")[0] == 200, "a second admin could not approve")

def budget():
    clear("plant")
    need(call("/budget", "lena", {"amount": 1000, "desktop": "plant"})[0] == 409, "a member set a budget")
    lift(0)
    try:
        job, item = start("plant")
        sent = state("plant")["sent"]
        code, out = approve("plant", item, "lena")
        st = state("plant")
        why = st["decide"][item]["body"]
        need(code == 409 and "nothing was run" in out["error"], (code, out))
        need(why.startswith("Stopped by budget: desktop budget"), why)
        need(st["job"]["state"] == "queued" and st["sent"] == sent, st["job"])
        need("worker.started" not in [e["type"] for e in st["events"] if e.get("job") == job], "worker ran")
    finally:
        lift(1000)
    for _ in range(3):
        st = state("plant")
        if st["job"]["state"] == "done":
            break
        need(approve("plant", st["open"][0], "lena")[0] == 200, "approve after raise")
    st = state("plant")
    need(st["job"]["state"] == "done" and st["sent"] == sent + 1, (st["job"], st["sent"]))
    return "%s stopped before its first effect, Decide said '%s', done after the raise" % (job, why[:60])

# ---- slot: the whole stack down and up (deploy/restart_check.sh)
def counts(label):
    for d in STORY:
        st = state(d)
        print("%s %s: jobs=%s open=%d ledger_entries=%d sent=%d chain_ok=%s relay_messages=%d" % (
            label, d, st["jobs"], len(st["open"]), st["entries"], st["sent"], st["chain_ok"], len(relay(d)[1])))

def head(d, n=None):
    """(entries, digest of the first n lines) of the signed Ledger file."""
    with open("/data/%s/ledger.jsonl" % d, "rb") as f:
        lines = f.readlines()
    n = len(lines) if n is None else n
    return len(lines), hashlib.sha256(b"".join(lines[:n])).hexdigest()

def anchored():
    was = json.loads(os.environ["ANCHOR"])
    for d, (n, digest) in was["heads"].items():
        have, now = head(d, n)
        need(have >= n and now == digest, (d, "the ledger lost or changed history", n, have))
    req = urllib.request.Request(S + "/state", headers={"Authorization": "Bearer " + was["token"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        need(r.status == 200, "old sign-in refused")
    return "history of %d and %d entries kept; a sign-in from before the restart still works" % tuple(
        was["heads"][d][0] for d in STORY)

def hold():
    for d in STORY:
        clear(d)
        start(d)
        need(approve(d, state(d)["open"][0], USER[d])[0] == 200, "start")     # now held at the send
    counts("BEFORE")
    print("ANCHOR " + json.dumps({"heads": {d: head(d) for d in STORY}, "token": token("lena")}))
    return "one job held at its send on each desktop"

def finish():
    counts("AFTER")
    for d in STORY:
        st = state(d)
        need(st["chain_ok"] and len(st["open"]) == 1 and st["job"]["state"] == "held", st["job"])
        sent = st["sent"]
        need(approve(d, st["open"][0], USER[d])[0] == 200, "approve after restart")
        st = state(d)
        need(st["job"]["state"] == "done" and st["sent"] == sent + 1 and st["chain_ok"], (st["job"], st["sent"]))
    counts("DONE")
    return "both held jobs completed after the restart"

if __name__ == "__main__":
    mode = sys.argv[1:] or ["all"]
    if mode == ["hold"]:
        check("jobs held before the restart", hold)
    elif mode == ["finish"]:
        check("history and sign-in match the anchor kept on the host", anchored)
        check("jobs, Decide items, and Ledger survive the restart", finish)
    else:
        check("two users on two desktops at once, each held approval only for its desktop", two_jobs)
        check("real Buzz: the AURORA group's message is read back from the relay", real_buzz)
        check("an agent joins a LiveKit room with its own token; a wrong signature is refused", agent_joins)
        check("budget stops a job before its first effect and raising it lets it continue", budget)
    print("PROBE-END")
