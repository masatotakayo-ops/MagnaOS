"""STAND-IN for the agent's media client (LiveKit Agents is not installed): for every meeting of a desktop
that asked for the agent, ask AURORA for the agent's token and join with headless Chromium (join.js).
  python3 deploy/agent_runner.py <project> <person> <desktop> [ms to stay]      (host side, Linux)"""
import json, os, subprocess, sys, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
P, USER, DESK = sys.argv[1:4]
STAY = sys.argv[4] if len(sys.argv) > 4 else "3000"
ENV = dict(l.strip().split("=", 1) for l in open(os.path.join(HERE, ".env")))
COMPOSE = ["docker", "compose", "-p", P, "-f", os.path.join(HERE, "compose.yaml"), "--env-file", os.path.join(HERE, ".env")]

def out(*a):
    return subprocess.run(a, capture_output=True, text=True, timeout=60).stdout.strip()

def ip(service):
    return out("docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
               out(*COMPOSE, "ps", "-q", service))

def http(url, data, headers):
    with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=60) as r:
        return json.load(r)

form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora", "username": USER,
                               "password": os.environ.get("STAGING_PASSWORD") or ENV["STAGING_PASSWORD"]}).encode()
tok = http("http://%s:8080/realms/aurora/protocol/openid-connect/token" % ip("keycloak"), form,
           {"Host": "keycloak:8080"})["access_token"]
base, head = "http://%s:8765" % ip("slice"), {"Host": "slice", "Authorization": "Bearer " + tok,
                                             "Content-Type": "application/json"}
for room in http(base + "/meetings?desktop=" + DESK, None, head)["rooms"]:
    if not (room["live"] and room["pending"]):
        continue
    t = http(base + "/meeting/token", json.dumps({"room": room["room"], "desktop": DESK}).encode(), head)["token"]
    url = "ws://%s:7880/rtc?access_token=%s&protocol=9&auto_subscribe=1" % (ip("livekit"), t)
    r = subprocess.run(["node", os.path.join(HERE, "join.js"), url, STAY], capture_output=True, text=True, timeout=90,
                       env=dict(os.environ, NODE_PATH=out("npm", "root", "-g")))
    print(room["room"], r.stdout.strip() or r.stderr[-300:])
