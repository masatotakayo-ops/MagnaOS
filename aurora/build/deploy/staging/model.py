"""The one address for the model: http://model:11434. With AURORA_MODEL_UPSTREAM empty it is a
STAND-IN (fixed text, no model). With it set it passes /api/ calls to Ollama on the host."""
import hashlib, json, os, sys, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")]
from aurora_contracts import permissions as perm
from aurora_slice import egress

# Forwarding leaves this process, so the slice's guard cannot see it. The same rule runs here, on the
# mode the caller states with each request. No statement, or anything but "off", counts as air-gapped.
_ask = threading.local()
egress.guard(lambda: getattr(_ask, "mode", None) != "off", lambda host: setattr(_ask, "outside", host))

UP = os.environ.get("AURORA_MODEL_UPSTREAM", "").rstrip("/")
NAME = os.environ.get("AURORA_MODEL") or "stand-in"

def upstream(path, body=None):
    with urllib.request.urlopen(urllib.request.Request(UP + path, body, {"Content-Type": "application/json"}),
                                timeout=120) as r:
        return r.read()

ASKED = []          # STAND-IN only: which model each question named, for checks

def ready():
    """Ready means the named model can be asked for, not that a port is open."""
    if not UP:
        return True
    try:
        names = [m["name"] for m in json.loads(upstream("/api/tags"))["models"]]
    except perm.Refused:
        return True          # outside the stack: not probed, asked only when a caller says air-gap is off
    return NAME in names or NAME + ":latest" in names

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        _ask.mode = self.headers.get(egress.HEADER)
        try:
            if self.path == "/health":
                ok = ready()
                return self._send(200 if ok else 503, json.dumps({"model": NAME, "stand_in": not UP, "ready": ok}).encode())
            if self.path == "/api/tags":
                return self._send(200, upstream("/api/tags") if UP else json.dumps({"models": [{"name": NAME}, {"name": NAME + "-large"}]}).encode())
        except perm.Refused:
            return self._send(451, json.dumps({"outside": _ask.outside}).encode())
        except Exception as e:
            return self._send(503, json.dumps({"error": str(e)}).encode())
        if self.path == "/asked" and not UP:
            return self._send(200, json.dumps(ASKED).encode())
        self._send(404, b"{}")

    def do_POST(self):
        _ask.mode = self.headers.get(egress.HEADER)
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path != "/api/generate":
            return self._send(404, b"{}")
        try:
            if UP:
                out = upstream("/api/generate", body)
            else:      # the stand-in says which name it was asked for, and which words it got
                a = json.loads(body)
                asked = a.get("model") or NAME
                ASKED.append(asked)
                out = json.dumps({"model": asked, "done": True, "response":
                                  "STAND-IN: no model ran. Prompt %s received. Asked for %s." %
                                  (hashlib.sha256(str(a.get("prompt")).encode()).hexdigest()[:12], asked)}).encode()
        except perm.Refused:
            return self._send(451, json.dumps({"outside": _ask.outside}).encode())
        except Exception as e:
            return self._send(503, json.dumps({"error": str(e)}).encode())
        self._send(200, out)

if __name__ == "__main__":
    if sys.argv[1:] == ["health"]:
        with urllib.request.urlopen("http://127.0.0.1:11434/health", timeout=4) as r:
            sys.exit(0 if r.status == 200 else 1)
    ThreadingHTTPServer(("0.0.0.0", 11434), H).serve_forever()
