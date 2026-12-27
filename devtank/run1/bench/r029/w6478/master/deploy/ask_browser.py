"""Host side (needs Node Playwright; container addresses must be reachable, so Linux):
  python3 deploy/ask_browser.py <project>
A person types a question in the served page's Ask box. The job must show in Work, the answer on screen,
and the entries in the desktop's Ledger. There is no sign-in screen yet: the test sends Lena's token."""
import hashlib, json, os, socket, subprocess, sys, threading, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1]
ENV = dict(l.strip().split("=", 1) for l in open(os.path.join(HERE, ".env")))

def ip(service):
    cid = subprocess.run(["docker", "compose", "-p", P, "-f", os.path.join(HERE, "compose.yaml"), "--env-file",
                          os.path.join(HERE, ".env"), "ps", "-q", service], capture_output=True, text=True).stdout.strip()
    return subprocess.run(["docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", cid],
                          capture_output=True, text=True).stdout.strip()

def forward(target):
    """127.0.0.1 -> the slice, so the page's Host is one the service accepts."""
    s = socket.create_server(("127.0.0.1", 0))
    def pipe(a, b):
        try:
            while data := a.recv(65536):
                b.sendall(data)
        except OSError:
            pass
        finally:
            b.close()
    def serve():
        while True:
            a = s.accept()[0]
            b = socket.create_connection(target)
            threading.Thread(target=pipe, args=(a, b), daemon=True).start()
            threading.Thread(target=pipe, args=(b, a), daemon=True).start()
    threading.Thread(target=serve, daemon=True).start()
    return s.getsockname()[1]

form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora", "username": "lena",
                               "password": ENV["STAGING_PASSWORD"]}).encode()
with urllib.request.urlopen(urllib.request.Request("http://%s:8080/realms/aurora/protocol/openid-connect/token"
                            % ip("keycloak"), form, {"Host": "keycloak:8080"}), timeout=30) as r:
    token = json.load(r)["access_token"]
base = "http://127.0.0.1:%d" % forward((ip("slice"), 8765))
failed = 0
def check(name, ok, seen):
    global failed
    failed += not ok
    print("%s  %s: %s" % ("PASS" if ok else "FAIL", name, str(seen)[:400]), flush=True)

q = "What is slipping today? <img src=x onerror=window.PWNED=1>"
want = hashlib.sha256(q.encode()).hexdigest()[:12]
npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
r = subprocess.run(["node", os.path.join(HERE, "ask_browser.js"), base, token, q, os.environ.get("SHOT", "")],
                   capture_output=True, text=True, timeout=180, env=dict(os.environ, NODE_PATH=npm))
if r.returncode:
    print("FAIL  the browser run did not finish: " + r.stderr[-600:])
    sys.exit(1)
o = json.loads(r.stdout)
job, card = o["job"], o["card"]
check("the answer is on screen and carries the digest of the typed words", want in o["toast"], o["toast"])
check("Work holds the job: typed words, done, asker, answer",
      bool(card) and card[:3] == [q, "done", "lena"] and want in card[3], card)
check("the Work window shows the job", job in o["win"] and "What is slipping today?" in o["win"], (job, o["win"][:200]))
check("the typed markup ran nowhere", not o["pwned"], o["pwned"])
check("the desktop's Ledger has the job from created to verified", o["chain"] and o["trail"][:1] == ["job.created"]
      and o["trail"][-1:] == ["verify.pass"], o["trail"])
print("seen, not part of the verdict: console errors %s, outside requests %s" % (o["errors"][:6], o["outside"][:6]))
print("ask_browser: %d failed" % failed)
sys.exit(1 if failed else 0)
