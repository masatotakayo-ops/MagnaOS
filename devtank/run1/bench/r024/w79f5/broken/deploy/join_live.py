"""Host side (needs Node Playwright; container addresses must be reachable, so Linux):
  python3 deploy/join_live.py <project>
A headless Chromium makes a real WebRTC join to the stack's LiveKit with the token AURORA issued."""
import base64, hashlib, json, os, socket, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from aurora_slice import meeting

P = sys.argv[1]
WAIT = 10
ENV = dict(l.strip().split("=", 1) for l in open(os.path.join(HERE, ".env")))
COMPOSE = ["docker", "compose", "-p", P, "-f", os.path.join(HERE, "compose.yaml"), "--env-file", os.path.join(HERE, ".env")]

def run(*a):
    return subprocess.run(a, capture_output=True, text=True, timeout=180)

def ip(service):
    cid = run(*COMPOSE, "ps", "-q", service).stdout.strip()
    return run("docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", cid).stdout.strip()

def http(url, data=None, headers={}):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=60) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")

def token(user):
    form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora", "username": user,
                                   "password": ENV["STAGING_PASSWORD"]}).encode()
    return http("http://%s:8080/realms/aurora/protocol/openid-connect/token" % ip("keycloak"), form,
                {"Host": "keycloak:8080"})[1]["access_token"]

SIGN = {}
def call(path, user, body=None):
    SIGN.setdefault(user, token(user))
    return http("http://%s:8765%s" % (SLICE, path), None if body is None else json.dumps(body).encode(),
                {"Host": "slice", "Authorization": "Bearer " + SIGN[user], "Content-Type": "application/json"})

USER = {"plant": "lena", "finance": "pete"}
def joins(d):
    return [e for e in call("/state?desktop=" + d, USER[d])[1]["events"] if e["type"] == "meeting.join"]

def agent_token(d, room):
    code, out = call("/meeting/token", USER[d], {"room": room, "desktop": d})
    assert code == 200, out
    return out["token"]

def webrtc(tok):
    url = "ws://%s:7880/rtc?access_token=%s&protocol=9&auto_subscribe=1" % (LK, tok)
    r = subprocess.run(["node", os.path.join(HERE, "join.js"), url, "3000"], capture_output=True, text=True, timeout=90,
                       env=dict(os.environ, NODE_PATH=run("npm", "root", "-g").stdout.strip()))
    assert r.returncode == 0, r.stderr[-400:]
    state, seen = json.loads(r.stdout)
    assert state == "connected", (state, seen)

def signal_only(tok):
    """Open LiveKit's signal socket, never send media, hang up, and wait for LiveKit to notice."""
    with socket.create_connection((LK, 7880), timeout=10) as sock:
        sock.sendall(("GET /rtc?access_token=%s&protocol=9 HTTP/1.1\r\nHost: livekit\r\nConnection: Upgrade\r\n"
                      "Upgrade: websocket\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n"
                      % (tok, base64.b64encode(os.urandom(16)).decode())).encode())
        assert b" 101 " in sock.recv(4096)
        time.sleep(2)
    time.sleep(WAIT)

def report(d, entry, secret=None):
    """A join report for an entry already in the Ledger, signed as LiveKit signs."""
    body = json.dumps({"event": "participant_joined", "room": {"name": entry["data"]["id"]}, "participant": {
        "identity": "agent:%s:%s" % (d, entry["actor"]), "joinedAtMs": str(round(entry["ts"] * 1000))}}).encode()
    auth = meeting.token("aurora", secret or ENV["LIVEKIT_SECRET"], {"nbf": int(time.time()), "exp": int(time.time()) + 60,
                         "sha256": base64.b64encode(hashlib.sha256(body).digest()).decode()})
    return http("http://%s:8765/meeting/hook" % SLICE, body, {"Host": "slice", "Authorization": auth})

PASSED = FAILED = 0
def check(name, ok, seen):
    global PASSED, FAILED
    PASSED, FAILED = PASSED + bool(ok), FAILED + (not ok)
    print("%s  %s: %s" % ("PASS" if ok else "FAIL", name, str(seen)[:260]), flush=True)

def count():
    return {d: len(joins(d)) for d in USER}

def settle(want):
    for _ in range(20):
        if count() == want:
            break
        time.sleep(0.5)
    time.sleep(1)
    return count()

def verified():
    return all(run(*COMPOSE, "exec", "-T", "slice", "python", "-m", "aurora_slice.verify", "/data/" + d).returncode == 0
               for d in USER)

SLICE, LK = ip("slice"), ip("livekit")
stamp = int(time.time())
rooms = {d: "%s-standup-%d" % (d, stamp) for d in USER}
base = count()
n = lambda p, f: {"plant": base["plant"] + p, "finance": base["finance"] + f}
agent_token("plant", rooms["plant"])
check("a token alone records nothing", settle(base) == base, count())
signal_only(agent_token("plant", "plant-signal-%d" % stamp))
check("a signal socket with no media records nothing, also after LiveKit gives up on it", count() == base, count())
webrtc(agent_token("plant", rooms["plant"]))
got = settle(n(1, 0))
e = (joins("plant") or [None])[-1]
check("a real join writes one meeting.join on its desktop only", got == n(1, 0) and e["data"]["id"] == rooms["plant"],
      (got, e and {k: e[k] for k in ("seq", "type", "actor", "desktop", "data")}))
line = run(*COMPOSE, "exec", "-T", "slice", "grep", "-c", rooms["plant"] + '.*"type": "meeting.join"',
           "/data/plant/ledger.jsonl").stdout.strip()
check("the entry is signed, on disk, and both Ledgers verify", e and len(e["sig"]) == 128 and line == "1" and verified(),
      "sig %d hex, %s line(s) in the plant file" % (len(e["sig"]), line))
webrtc(agent_token("finance", rooms["finance"]))
got = settle(n(1, 1))
check("a finance join goes to the finance Ledger", got == n(1, 1) and joins("finance")[-1]["data"]["id"] == rooms["finance"], got)
code = report("plant", dict(e, ts=e["ts"] + 1), secret="x" * 64)[0]
check("a report signed with another secret is refused", code == 401 and count() == n(1, 1), (code, count()))
again = report("plant", e)
check("the same join delivered twice is one entry", again == (200, {"recorded": False}) and count() == n(1, 1), (again, count()))
webrtc(agent_token("plant", rooms["plant"]))
got = settle(n(2, 1))
check("a rejoin is a second entry", got == n(2, 1), got)
run(*COMPOSE, "restart", "slice")
run(*COMPOSE, "up", "-d", "--wait", "slice")
SLICE = ip("slice")
again = report("plant", e)
check("after a slice restart the entries stay, verify, and a late redelivery adds nothing",
      again == (200, {"recorded": False}) and count() == n(2, 1) and verified(), (again, count()))
print("join_live: %d passed, %d failed" % (PASSED, FAILED))
sys.exit(1 if FAILED else 0)
