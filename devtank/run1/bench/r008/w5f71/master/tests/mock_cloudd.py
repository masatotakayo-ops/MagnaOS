"""A stand-in for AgentVerse cloudd on a real socket. It serves only the pinned route paths and,
like cloudd, asks nobody who they are. Every request it sees is recorded."""
import json, os, re, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

with open(os.path.join(os.path.dirname(__file__), "cloudd_routes.json")) as f:
    ROUTES = [(re.compile("^" + re.sub(r"\{\*?\w+\}", "[^/]+", p) + "$"), v) for p, v in json.load(f).items()]

class Handler(BaseHTTPRequestHandler):
    def _any(self):
        length = int(self.headers.get("Content-Length") or 0)
        self.server.bodies.append(self.rfile.read(length))
        path = self.path.split("?")[0]
        self.server.seen.append((self.command, path))
        hit = [v for r, v in ROUTES if r.match(path)]
        code = 404 if not hit else 200 if self.command in hit[0] else 405
        body = json.dumps({"route": code == 200}).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _any

    def log_message(self, *a):
        pass

def start():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.seen, server.bodies = [], []
    threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
    base = "http://127.0.0.1:%d" % server.server_address[1]
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def transport(req):
        b = req["body"]
        data = b if b is None or isinstance(b, bytes) else json.dumps(b).encode()
        r = urllib.request.Request(base + req["path"], data=data, method=req["method"])
        with opener.open(r, timeout=5) as resp:
            return json.load(resp)
    return server, transport
