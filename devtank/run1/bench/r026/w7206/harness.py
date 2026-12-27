"""No Docker: the served page and the three windows over one engine with the in-memory Buzz. No sign-in."""
import json, sys, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
sys.path.insert(0, sys.argv[1])
from aurora_contracts import permissions as perm
from aurora_slice import brand, core, desktops, places, server
app, lock, data = core.Slice(desktops.story_for("plant"), sys.argv[3] + "/plant"), threading.RLock(), sys.argv[3]
p = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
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
            return self.send(200, places.page(html) if hasattr(places, "page") else html, "text/html")
        if u.path in ("/inbox", "/calendar", "/files"): return self.answer(lambda: places.get(u.path, app, lock, p, "plant", data, u.query))
        self.send(404, b"{}")
    def do_POST(self):
        a = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.answer(lambda: places.post(self.path, app, lock, p, "plant", data, a))
HTTPServer(("127.0.0.1", int(sys.argv[2])), H).serve_forever()
