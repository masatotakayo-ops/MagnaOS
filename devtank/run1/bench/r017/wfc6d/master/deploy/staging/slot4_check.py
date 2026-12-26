"""Agent joins LiveKit; a desktop budget stops a job and raising it lets it go on. Run in the slice service:
docker compose -p P -f deploy/compose.yaml --env-file deploy/.env exec -T -e PW=<STAGING_PASSWORD> \
  -e LIVEKIT_SECRET=<LIVEKIT_SECRET> slice python deploy/staging/slot4_check.py
PLANT=badkey signs the good token with a wrong secret: the run must go red."""
import base64, json, os, socket, struct, sys, time, urllib.error, urllib.parse, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
results = []

def check(name, ok, seen=""):
    results.append(bool(ok))
    print("%s %s %s" % ("PASS" if ok else "FAIL", name, str(seen)[:200]))

def http(url, tok=None, body=None):
    req = urllib.request.Request(url, None if body is None else json.dumps(body).encode(),
                                 {"Content-Type": "application/json", **({"Authorization": "Bearer " + tok} if tok else {})})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

def join(token):
    """A real signal join: WebSocket upgrade, then the first server message. -> (status, first byte, socket)."""
    s = socket.create_connection(("livekit", 7880), timeout=10)
    q = urllib.parse.urlencode({"access_token": token, "protocol": 15, "auto_subscribe": 1, "sdk": "python"})
    s.sendall(("GET /rtc?%s HTTP/1.1\r\nHost: livekit:7880\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
               "Sec-WebSocket-Version: 13\r\nSec-WebSocket-Key: %s\r\n\r\n"
               % (q, base64.b64encode(os.urandom(16)).decode())).encode())
    f = s.makefile("rb")
    status = int(f.readline().split()[1])
    while f.readline() not in (b"\r\n", b""):
        pass
    first = b""
    if status == 101:
        _op, n = f.read(2)
        if n == 126:
            n = struct.unpack(">H", f.read(2))[0]
        first = f.read(n)[:1]
    return status, first, s

def livekit():
    from aurora_contracts import permissions as perm
    from aurora_contracts.adapters.livekit_token import agent_token, sign
    secret, room = os.environ["LIVEKIT_SECRET"], "plant-standup-%d" % int(time.time())
    places = {room: perm.Place("plant", "internal")}
    bot = perm.Principal("yield-analyst", "Member", kind="agent", owner="lena", desktops=frozenset({"plant"}))
    good = agent_token(bot, "plant", room, places, "aurora",
                       "wrong-" + secret if os.environ.get("PLANT") == "badkey" else secret)
    admin = sign({"iss": "aurora", "exp": int(time.time()) + 300,
                  "video": {"roomCreate": True, "roomAdmin": True, "room": room}}, secret)
    rpc = "http://livekit:7880/twirp/livekit.RoomService/"
    validate = lambda t: http("http://livekit:7880/rtc/validate?access_token=" + t)
    check("room made", http(rpc + "CreateRoom", admin, {"name": room})[0] == 200)
    head, body, sig = good.split(".")
    claims = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    other = base64.urlsafe_b64encode(json.dumps(dict(claims, sub="lena")).encode()).rstrip(b"=").decode()
    bad = {"wrong secret": sign(claims, "x" * 64), "changed name, old signature": head + "." + other + "." + sig,
           "unknown key": sign(dict(claims, iss="nobody"), secret),
           "expired": sign(dict(claims, nbf=1, exp=int(time.time()) - 3600), secret)}
    for name, t in bad.items():
        v, j = validate(t), join(t)
        j[2].close()
        check("refused: " + name, v[0] == 401 and j[0] == 401, (v[0], v[1].strip(), j[0]))
    v = validate(good)
    check("server validates the agent token", v[0] == 200, v)
    status, first, conn = join(good)
    check("agent joins (101, join message)", status == 101 and first == b"\x0a", (status, first))
    people = json.loads(http(rpc + "ListParticipants", admin, {"room": room})[1]).get("participants", [])
    seen = [(x["identity"], x.get("kind"), x.get("permission", {}).get("can_publish", False),
             x.get("permission", {}).get("can_publish_data", False)) for x in people]
    check("server lists the agent: visible, cannot publish", seen == [("yield-analyst", "AGENT", False, False)], seen)
    code = http(rpc + "DeleteRoom", good, {"room": room})[0]
    check("agent token cannot run the room", code in (401, 403), code)
    conn.close()
    http(rpc + "DeleteRoom", admin, {"room": room})
    for name, args in (("person", (perm.Principal("lena", "Member", desktops=frozenset({"plant"})), "plant", room)),
                       ("other desktop's agent", (perm.Principal("b", "Member", kind="agent", owner="pete",
                                                                 desktops=frozenset({"finance"})), "plant", room))):
        try:
            agent_token(*args, places, "aurora", secret)
            check("no token for " + name, False)
        except perm.Refused as e:
            check("no token for " + name, True, e)

def budget():
    import keycloak
    from aurora_slice import core

    def token(user):
        form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora", "username": user,
                                       "password": os.environ["PW"]}).encode()
        with urllib.request.urlopen(keycloak.ISSUER + "/protocol/openid-connect/token", form, timeout=15) as r:
            return json.load(r)["access_token"]
    lena, pete, olga = token("lena"), token("pete"), token("olga")
    S = "http://127.0.0.1:8765"                  # the running slice service itself
    say = lambda t, text: http(S + "/say", t, {"text": text})
    state = lambda after=-1: json.loads(http(S + "/state?after=%d" % after, lena)[1])
    r = say(olga, "set the budget to 0")
    check("admin sets the plant budget to 0", r[0] == 200, r)
    start = state()
    last = max([e["seq"] for e in start["events"]], default=-1)
    say(lena, core.load_story()["request"])
    r = say(lena, "approve the start")
    check("start refused over budget", r[0] == 409 and "desktop budget" in r[1], r)
    st = state(last)
    types = [e["type"] for e in st["events"]]
    check("no effect: no worker, no message", "worker.started" not in types and st["sent"] == start["sent"]
          and st["job"]["state"] == "queued", (types, st["sent"], st["job"]["state"]))
    bodies = [e["data"].get("body", "") for e in st["events"] if e["type"] == "decision.needed"]
    check("Decide shows the reason", any("desktop budget" in b for b in bodies), bodies)
    for name, t in (("the asker (Member)", lena), ("the finance member", pete)):
        r = say(t, "raise the budget to 60")
        check("%s cannot raise it" % name, r[0] in (403, 409), r[0])
    r = say(olga, "raise the budget to 60")
    check("admin raises it", r[0] == 200, r)
    for text in ("approve the start", "approve the send"):
        r = say(lena, text)
        check("same job goes on: " + text, r[0] == 200, r)
    st2 = state(last)
    check("job done, one message, chain ok", (st2["job"]["id"], st2["job"]["state"], st2["sent"], st2["chain_ok"])
          == (st["job"]["id"], "done", start["sent"] + 1, True), (st2["job"]["id"], st2["job"]["state"], st2["sent"]))
    say(olga, "set the budget to 100000")

for part in (livekit, budget):
    try:
        part()
    except Exception as e:
        check("%s part finished" % part.__name__, False, repr(e))
print("%d passed, %d failed" % (sum(results), len(results) - sum(results)))
sys.exit(0 if all(results) else 1)
