"""No Docker: the served signed-in page plus /board, /settings, /team, /meetings over one engine. No sign-in.
python3 harness.py <tree> <port> <data>. POST /seed {text} makes a real job."""
import json, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
sys.path.insert(0, sys.argv[1])
from aurora_contracts import permissions as perm
from aurora_slice import answer, board, brand, core, desktops, server, settings_api, team, truth, workspace
top = workspace.Workspace(sys.argv[3])
app, lock = core.Slice(desktops.story_for("plant"), sys.argv[3] + "/plant", holder=top.settings), threading.RLock()
p = perm.Principal("zq-lena", "Admin", desktops=frozenset({"plant"}), admin_of=frozenset({"plant"}))
offered = lambda: ["stand-in"]
class Fake:
    name = "stand-in"
    def reply(self, p, desktop, text): return {"response": "Stand-in: " + text, "done": True}
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, kind="application/json"):
        self.send_response(code); self.send_header("Content-Type", kind + "; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def answer(self, fn):
        try: self.send(200, json.dumps(fn()).encode())
        except (perm.Refused, KeyError, ValueError) as e: self.send(409, json.dumps({"error": str(e)}).encode())
        except OSError as e: self.send(503, json.dumps({"error": str(e)}).encode())
    def do_GET(self):
        u = urlparse(self.path); got = brand.font(u.path)
        if got: return self.send(200, *got)
        if u.path == "/":
            html = server.page(server.HERE + "/mockup.html")
            return self.send(200, truth.page(settings_api.page(html)), "text/html")
        def read():
            with lock:
                if u.path == "/board": return board.board(app, "plant", int(parse_qs(u.query).get("after", ["-1"])[0]), p)
                if u.path == "/settings": return settings_api.view(top.settings, p, offered)
                if u.path in ("/team", "/meetings"): return team.get(app, lock, p, "plant", u.path, parse_qs(u.query))
            raise KeyError("no such path")
        self.answer(read)
    def do_POST(self):
        a = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        def write():
            if self.path == "/say":
                job, said = answer.ask(app, lock, lambda: None, a["text"], p, "plant", Fake())
                return {"said": said, "job": job.id}
            with lock:
                if self.path == "/settings": return settings_api.change(top.settings, p, a["key"], a["value"], offered)
                pass
                if self.path == "/budget": return {"held": app.set_budget("plant", a["amount"], p)}
                if self.path == "/ask": app.ask(a["text"], p, "plant"); return {}
                if self.path == "/decide": {"approve": app.approve, "deny": app.deny}[a["decision"]](a["id"], p); return {}
            raise KeyError("no such path")
        self.answer(write)
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2])), H).serve_forever()
