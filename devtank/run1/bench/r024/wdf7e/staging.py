"""The brand walk against the running staging stack: python3 -B staging.py <master> <project>.
Forwards 127.0.0.1:<free port> to the slice container, signs in at the real Keycloak, runs walk.js."""
import json, os, socket, subprocess, sys, threading, time, urllib.parse, urllib.request
M, P = os.path.abspath(sys.argv[1]), sys.argv[2]
sys.path[:0] = [M, os.path.join(M, "tools", "brand")]
import score
from aurora_slice.core import load_story
ENV = dict(l.strip().split("=", 1) for l in open(os.path.join(M, "deploy", ".env")))
def ip(s):
    cid = subprocess.check_output(["docker", "compose", "-p", P, "-f", M + "/deploy/compose.yaml", "--env-file", M + "/deploy/.env", "ps", "-q", s], text=True).strip()
    return subprocess.check_output(["docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", cid], text=True).strip()
def pipe(a, b):
    try:
        while True:
            d = a.recv(65536)
            if not d: break
            b.sendall(d)
    except OSError: pass
    for x in (a, b):
        try: x.shutdown(socket.SHUT_RDWR)
        except OSError: pass
slice_ip = ip("slice")
L = socket.create_server(("127.0.0.1", 0), backlog=64)
def accept():
    while True:
        c, _ = L.accept(); u = socket.create_connection((slice_ip, 8765))
        for a, b in ((c, u), (u, c)): threading.Thread(target=pipe, args=(a, b), daemon=True).start()
threading.Thread(target=accept, daemon=True).start()
form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora", "username": "lena", "password": ENV["STAGING_PASSWORD"]}).encode()
tok = json.load(urllib.request.urlopen(urllib.request.Request("http://%s:8080/realms/aurora/protocol/openid-connect/token" % ip("keycloak"), form, {"Host": "keycloak:8080"}), timeout=60))["access_token"]
p = subprocess.run(["node", M + "/tools/brand/walk.js", "http://127.0.0.1:%d/" % L.getsockname()[1], tok], capture_output=True, text=True, timeout=250, env=dict(os.environ, REQUEST=load_story()["request"]))
assert p.returncode == 0, p.stderr[-2000:]
res = json.loads(p.stdout); json.dump(res, open("staging_walk.json", "w"), ensure_ascii=False)
v = score.score(res); ok = set(json.load(open(M + "/tools/brand/oxford_ok.json")))
v["oxford"] = {t: w for t, w in v["oxford"].items() if t not in ok}
print("staging screens", len(res["screens"]), "strings", sum(map(len, res["screens"].values())))
print("faces", res["faces"]); print("fonts fetched", sorted(set(map(tuple, res["fonts"]))))
for k, d in v.items(): print(k, len(d), list(d)[:8] if k != "console" else [e for e in d if e.startswith(("4", "5", "Refused"))][:8])
