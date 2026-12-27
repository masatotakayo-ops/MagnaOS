"""python3 -B harness.py <tree> <node script> [args]: no Docker. The served page as slice_service composes it, over one
engine with the in-memory Buzz, a stand-in LiveKit room list, and one mail and one calendar drop file. No sign-in."""
import json, os, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
sys.path.insert(0, os.path.abspath(sys.argv[1])); sys.dont_write_bytecode = True
from aurora_contracts import permissions as perm
from aurora_slice import admin, board, brand, core, desktops, places, server, settings_api, team
rooms = {"plant-standup": [{"identity": "agent:plant:yield-analyst"}]}
def livekit(method, grant, body):
    if method == "ListRooms": return {"rooms": [{"name": n} for n in rooms]}
    if method == "ListParticipants": return {"participants": rooms.get(body["room"], [])}
    rooms.setdefault(body["name"], []); return {}
team._livekit = livekit
sys.path.insert(0, os.path.join(os.path.abspath(sys.argv[1]), "tests"))
from aurora_slice import mocks
from test_team import Relay
relay = Relay(); mocks.MockBuzz = lambda: relay
data = tempfile.mkdtemp(); app, lock = core.Slice(desktops.story_for("plant"), data + "/plant"), threading.RLock()
p = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
d = places.person_dir(data, "lena"); os.makedirs(d)
json.dump([{"source": "Mail", "from": "Sam", "subject": "Lot 4472", "body": "Can we rerun it?", "at": "2026-12-27T08:00:00+00:00"}], open(d + "/mail.json", "w"))
ada = perm.Principal("ada", "Admin", desktops=frozenset({"plant"}))
app.approve(team.new_group(app, ada, "plant", "Line two", ["lena"], ["yield-analyst"]), ada)
team.say_in(app, p, "plant", "line-two", "Oven two is back.")
os.makedirs(data + "/_places/plant/projects/line3/src"); open(data + "/_places/plant/projects/line3/notes.txt", "w").write("Reflow notes")
app.say(app.story["request"], p)
team.propose_post(app, p, "plant", "line-two", "Draft answer")
def page():
    html = server.page(server.HERE + "/mockup.html")
    return places.page(admin.page(settings_api.page(html)))
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, kind="application/json"):
        self.send_response(code); self.send_header("Content-Type", kind + "; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def answer(self, fn):
        try: self.send(200, json.dumps(fn()).encode())
        except (perm.Refused, KeyError, ValueError) as e: self.send(409, json.dumps({"error": str(e)}).encode())
        except (OSError, ConnectionError) as e: self.send(503, json.dumps({"error": str(e)}).encode())
    def do_GET(self):
        u = urlparse(self.path); got = brand.font(u.path); q = parse_qs(u.query)
        if got: return self.send(200, *got)
        if u.path == "/": return self.send(200, page(), "text/html")
        if u.path == "/board": return self.answer(lambda: board.board(app, "plant", int(q.get("after", ["-1"])[0]), p))
        if u.path in ("/team", "/meetings"): return self.answer(lambda: team.get(app, lock, p, "plant", u.path, q))
        if u.path in ("/inbox", "/calendar", "/files"): return self.answer(lambda: places.get(u.path, app, lock, p, "plant", data, u.query))
        self.send(404, b"{}")
    def do_POST(self):
        a = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path.startswith("/team/") or self.path.startswith("/meeting/"): return self.answer(lambda: team.post(app, lock, lambda: None, p, "plant", self.path, a))
        if self.path in places.PATHS: return self.answer(lambda: places.post(self.path, app, lock, p, "plant", data, a))
        self.send(404, b"{}")
s = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
sys.exit(subprocess.run(["node"] + sys.argv[2:], env=dict(os.environ, NODE_PATH=npm, BASE="http://127.0.0.1:%d" % s.server_port), timeout=280).returncode)
