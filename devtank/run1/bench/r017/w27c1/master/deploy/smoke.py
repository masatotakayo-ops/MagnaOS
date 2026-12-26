"""Behaviour checks, run by smoke.sh inside the aurora container. Standard library only.
Every check prints one PASS or FAIL line. The last line is PROBE-END."""
import base64, hashlib, hmac, json, os, sys, tempfile, threading, time, urllib.error, urllib.parse, urllib.request

E = os.environ
sys.path.insert(0, os.getcwd())

def http(url, body=None, headers=None, form=False, timeout=15):
    h = dict(headers or {})
    if body is not None:
        body = (urllib.parse.urlencode(body) if form else json.dumps(body)).encode()
        h.setdefault("Content-Type", "application/x-www-form-urlencoded" if form else "application/json")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, body, h), timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()

def check(name, fn):
    try:
        note = fn()
        print("PASS  " + name + (" (%s)" % note if note else ""))
    except Exception as e:
        print("FAIL  %s: %s %s" % (name, type(e).__name__, str(e)[:200]))

def need(cond, why):
    if not cond:
        raise AssertionError(why)

def b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def unb64(s):
    return json.loads(base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)))

PORT = int(E.get("AURORA_PORT", "8765"))
MINE = "http://127.0.0.1:%d" % PORT

def refuses_unsigned():
    for h in ({}, {"Authorization": "Bearer a.b.c"}):
        code, _ = http(MINE + "/state", headers=h)
        need(code == 401, "running service answered %s without a valid token" % code)

def story():
    """The whole story over HTTP, on a server of its own in this container, so a second run of
    the smoke test starts clean. It tests the code in the image, not the running service's state."""
    from aurora_slice.core import load_story
    from aurora_slice.server import make
    s = load_story()
    srv = make(0, s, tempfile.mkdtemp(prefix="smoke-"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        url = "http://127.0.0.1:%d" % srv.server_port
        auth = {"Authorization": "Bearer " + srv.realm.token(s["person"]["id"], now=time.time())}
        for text in (s["request"], "approve the start", "approve the send"):
            code, out = http(url + "/say", {"text": text}, auth)
            need(code == 200, "say %r -> %s %s" % (text, code, out[:100]))
        st = json.loads(http(url + "/state", headers=auth)[1])
        need(st["job"]["state"] == "done", "job is " + st["job"]["state"])
        need(st["sent"] == 1, "%s messages sent, want 1" % st["sent"])
        need(st["chain_ok"], "ledger chain broken")
        return "job done, 1 message, ledger verifies"
    finally:
        srv.shutdown()

KC = "http://%s:8080" % E.get("SVC_KEYCLOAK", "keycloak")

def token_call(password):
    return http(KC + "/realms/master/protocol/openid-connect/token",
                {"grant_type": "password", "client_id": "admin-cli", "username": E.get("KC_USER", ""),
                 "password": password}, form=True)

def keycloak_signs():
    code, out = token_call(E.get("KC_PASS", ""))
    need(code == 200, "token request -> %s" % code)
    head = unb64(json.loads(out)["access_token"].split(".")[0])
    keys = json.loads(http(KC + "/realms/master/protocol/openid-connect/certs")[1])["keys"]
    need(head["alg"] == "RS256", "alg " + head["alg"])
    need(any(k["kid"] == head["kid"] and k["alg"] == "RS256" for k in keys), "signing key not published")
    return "RS256 token, key published"

def keycloak_refuses():
    code, out = token_call("wrong-" + E.get("KC_PASS", ""))
    # 26.8.4 answers 400 (RFC 6749), older releases 401: the error name is what proves the reason
    need(code in (400, 401) and json.loads(out).get("error") == "invalid_grant",
         "wrong password -> %s %s" % (code, out[:100]))

LK = "http://%s:7880" % E.get("SVC_LIVEKIT", "livekit")

def lk_token(secret):
    key = E.get("LK_KEYS", "").partition(":")[0].strip()
    msg = b64(b'{"alg":"HS256","typ":"JWT"}') + "." + b64(json.dumps(
        {"iss": key, "exp": int(time.time()) + 60, "video": {"roomCreate": True, "roomList": True}}).encode())
    return msg + "." + b64(hmac.new(secret.encode(), msg.encode(), hashlib.sha256).digest())

def lk(method, body, secret):
    return http(LK + "/twirp/livekit.RoomService/" + method, body,
                {"Authorization": "Bearer " + lk_token(secret)})

def livekit_room():
    secret = E.get("LK_KEYS", "").partition(":")[2].strip()
    name = "smoke-%d-%d" % (time.time(), os.getpid())
    need(lk("CreateRoom", {"name": name}, secret)[0] == 200, "CreateRoom refused")
    try:
        rooms = json.loads(lk("ListRooms", {}, secret)[1]).get("rooms", [])
        need(name in [r["name"] for r in rooms], "room not listed")
    finally:
        lk("DeleteRoom", {"room": name}, secret)
    return "create, list, delete"

def livekit_refuses():
    code, _ = lk("ListRooms", {}, "x" * 40)
    need(code == 401, "forged token -> %s" % code)

BUZZ = E.get("SVC_BUZZ", "buzz")

def buzz_ready():
    code, _ = http("http://%s:8080/_readiness" % BUZZ)
    need(code == 200, "readiness -> %s" % code)

def buzz_info():
    code, out = http("http://%s:3000/" % BUZZ, headers={"Accept": "application/nostr+json"})
    need(code == 200, "relay information -> %s" % code)
    return json.loads(out).get("name")

def model():
    url = E.get("AURORA_MODEL_URL", "").rstrip("/")     # the one model setting
    need(url, "AURORA_MODEL_URL is not set on the aurora service")
    code, out = http(url + "/api/tags")
    need(code == 200, "tags -> %s" % code)
    names = [m["name"] for m in json.loads(out)["models"]]
    want = E.get("AURORA_MODEL") or (names[0] if names else "")
    need(want in names, "model %r not in %s" % (want, names))
    code, out = http(url + "/api/generate", {"model": want, "prompt": "Reply with the word ready.",
                     "stream": False, "think": False, "options": {"num_predict": 8}}, timeout=180)
    need(code == 200 and json.loads(out).get("response", "").strip(), "generate -> %s %s" % (code, out[:100]))
    return want + " at " + url

check("aurora running service refuses a missing and a forged token", refuses_unsigned)
check("aurora story over HTTP (NOCA, Buzz, mail, and Keycloak are mocks inside the slice)", story)
check("keycloak issues a signed token", keycloak_signs)
check("keycloak refuses a wrong password", keycloak_refuses)
check("livekit room calls with the server key", livekit_room)
check("livekit refuses a forged token", livekit_refuses)
if not E.get("BUZZ_STANDIN"):
    check("buzz relay ready", buzz_ready)
    check("buzz relay information", buzz_info)
def buzz_round_trip():
    sys.path.insert(0, os.path.join(os.getcwd(), "deploy", "staging"))
    import buzz_check
    r = buzz_check.run()
    return "private stream, agent as bot, event %s read back" % r["event"][:12]

if not E.get("BUZZ_STANDIN"):
    check("buzz: an agent posts to a new AURORA group through the adapter and reads it back", buzz_round_trip)
check("model answers", model)
print("PROBE-END")
