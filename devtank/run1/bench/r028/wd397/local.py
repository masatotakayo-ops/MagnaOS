"""local.py <tree> <command...>: the served page of that tree (same rewrites as the stack), with canned /admin and /settings.
No Docker: a fast harness for words and layout only; the live run (run.sh) is the proof."""
import json, os, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
tree = os.path.abspath(sys.argv[1]); sys.path.insert(0, tree); sys.dont_write_bytecode = True
from aurora_slice import admin, brand, first_run, places, server, settings_api, web
from aurora_contracts import settings
class Run:
    done = True
    record = {"workspace": "Acme Robotics", "desktops": {"plant": "Plant", "finance": "Finance"}}
html = server.page(os.path.join(server.HERE, "mockup.html"))
html = first_run.home(html, Run(), ["finance", "plant", "personal"])
html = places.page(admin.page(settings_api.page(html)))
def row(k, label, type_, value, may=True, **more):
    return dict(key=k, label=label, type=type_, value=value, may_change=may, scope="workspace", **more)
SET = {"not_connected": len(settings.CATALOG) - 4, "rows": [
    row("sys.airgap", "Air-gapped mode", "bool", False),
    row("sys.model", "Model", "str", "", options=["", "stand-in", "stand-in-large"], default_name="stand-in", reachable=True),
    row("aur.worker_answer", "Answering a worker's own request", "str", "in-scope", options=["approvable", "refuse-only", "in-scope"]),
    row("aur.warn", "My budget warning, percent", "int", 80)]}
U = lambda i, n, r, offer: {"id": i, "username": i, "name": n, "role": r, "desktops": ["plant", "finance"], "offer": offer}
ADM = {"you": "omar", "users": [U("omar", "Omar Haddad", "Owner", []), U("lena", "Lena Fischer", "Member", ["Admin", "Viewer"]), U("moe", "Moe Schulz", "Member", ["Admin", "Viewer"]), U("vic", "Vic Stone", "Viewer", ["Admin", "Member"])],
       "waiting": [{"id": "w1", "user": "lena", "name": "Lena Fischer", "role": "Admin", "was": "Member", "may_decide": True},
                   {"id": "w2", "user": "vic", "name": "Vic Stone", "role": "Member", "was": "Viewer", "may_decide": False}],
       "desktops": [{"key": "finance", "on": False}, {"key": "plant", "on": True, "may_change": True, "spent": 12, "limit": None, "waiting": [{"id": "b1", "amount": 500.0, "may_decide": True}, {"id": "b2", "amount": 9.0, "may_decide": False}]}]}
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, kind="application/json"):
        self.send_response(code); self.send_header("Content-Type", kind + "; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        p = self.path.split("?")[0]
        got = brand.font(p) or web.artwork(p)
        if got: return self.send(200, *got)
        if p == "/": return self.send(200, html, "text/html")
        if p == "/settings": return self.send(200, json.dumps(SET).encode())
        if p == "/admin": return self.send(200, json.dumps(ADM).encode())
        self.send(503, b'{"error":"not in this harness"}')
    do_POST = do_GET
s = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
sys.exit(subprocess.run(sys.argv[2:], env=dict(os.environ, BASE="http://127.0.0.1:%d" % s.server_port)).returncode)
