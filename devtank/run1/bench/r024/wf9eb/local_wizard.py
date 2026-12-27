# The /setup page without a stack (a fake /setup answers), to debug the browser steps.
import json, os, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "master"))
from aurora_slice import first_run, server, web
H_=server.HERE
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,code,body,kind="text/html"):
        self.send_response(code); self.send_header("Content-Type",kind); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        got=web.font(self.path) or web.artwork(self.path)
        if got: return self.send(200,*got)
        if self.path=="/setup/options": return self.send(200,b'{"models":["stand-in","stand-in-large"]}',"application/json")
        if self.path in ("/","/setup") and not getattr(H,"done",0):
            return self.send(200, first_run.wizard(server.page(os.path.join(H_,"mockup.html")), open(os.path.join(H_,"first_run.js"),"rb").read()))
        self.send(200,web.SIGNIN)
    def do_POST(self):
        a=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if a.get("code")!="right": return self.send(409,b'{"error":"setup refused: the setup code is wrong"}',"application/json")
        print(json.dumps(a),flush=True); H.done=1; self.send(200,b"{}","application/json")
ThreadingHTTPServer(("0.0.0.0",8765),H).serve_forever()
