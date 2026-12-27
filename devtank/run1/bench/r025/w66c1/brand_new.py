# L4 on the two screens this merge adds (/setup and the live Settings window). No Docker. python3 -B brand_new.py
import json, os, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(W, "master"))
from aurora_slice import brand, first_run, server, settings_api, web
from aurora_contracts import permissions as perm, settings
from aurora_slice import workspace
import tempfile
html = server.page(os.path.join(server.HERE, "mockup.html"))
script = open(os.path.join(server.HERE, "first_run.js"), "rb").read()
top = workspace.Workspace(tempfile.mkdtemp()); ada = perm.Principal("ada", "Admin")
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = self.path.split("?")[0]; got = brand.font(p) or web.artwork(p)
        if p == "/setup/options": got = json.dumps({"models": ["stand-in", "stand-in-large"]}).encode(), "application/json"
        elif p == "/settings": got = json.dumps(settings_api.view(top.settings, ada, lambda: ["stand-in"])).encode(), "application/json"
        elif p == "/setup": got = first_run.wizard(html, script), "text/html"
        elif p == "/": got = settings_api.page(html), "text/html"
        code = 200 if got else 401          # like the stack: no sign-in on /setup, so /board is refused
        if not got: got = b"{}", "application/json"
        self.send_response(code); self.send_header("Content-Type", got[1] + "; charset=utf-8")
        self.send_header("Content-Security-Policy", brand.CSP); self.end_headers(); self.wfile.write(got[0])
s = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
base = "http://127.0.0.1:%d" % s.server_address[1]
import subprocess
sys.exit(subprocess.run(["node", os.path.join(W, "brand_new.js"), base], env=dict(os.environ, NODE_PATH=subprocess.check_output(["npm","root","-g"],text=True).strip())).returncode)
