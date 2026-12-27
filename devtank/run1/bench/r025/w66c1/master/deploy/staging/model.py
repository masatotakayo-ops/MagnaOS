"""The one address for the model: http://model:11434. With AURORA_MODEL_UPSTREAM empty it is a
STAND-IN (fixed text, no model). With it set it passes /api/ calls to Ollama on the host."""
import hashlib, json, os, sys, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UP = os.environ.get("AURORA_MODEL_UPSTREAM", "").rstrip("/")
NAME = os.environ.get("AURORA_MODEL") or "stand-in"
STAND_INS = [NAME, NAME + "-large", "stand-in-b"]        # several names, so a change of model can be seen; neither is a model

def upstream(path, body=None):
    with urllib.request.urlopen(urllib.request.Request(UP + path, body, {"Content-Type": "application/json"}),
                                timeout=120) as r:
        return r.read()

def ready():
    """Ready means the named model can be asked for, not that a port is open."""
    if not UP:
        return True
    names = [m["name"] for m in json.loads(upstream("/api/tags"))["models"]]
    return NAME in names or NAME + ":latest" in names

ASKED = []          # STAND-IN only: which model each question named, for checks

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
        try:
            if self.path == "/health":
                ok = ready()
                return self._send(200 if ok else 503, json.dumps({"model": NAME, "stand_in": not UP, "ready": ok}).encode())
            if self.path == "/api/tags":
                return self._send(200, upstream("/api/tags") if UP else json.dumps({"models": [{"name": n} for n in STAND_INS]}).encode())
        except Exception as e:
            return self._send(503, json.dumps({"error": str(e)}).encode())
        if self.path == "/asked" and not UP:
            return self._send(200, json.dumps(ASKED).encode())
        self._send(404, b"{}")

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path != "/api/generate":
            return self._send(404, b"{}")
        try:
            if not UP:
                ASKED.append(json.loads(body).get("model"))
            if UP:
                out = upstream("/api/generate", body)
            else:      # the stand-in says which name it was asked for, and which prompt it got
                q = json.loads(body or b"{}")
                asked = q.get("model") or NAME
                out = json.dumps({"model": asked, "done": True, "response": "STAND-IN: no model ran. Asked for %s. Prompt %s received." %
                                  (asked, hashlib.sha256(str(q.get("prompt")).encode()).hexdigest()[:12])}).encode()
        except Exception as e:
            return self._send(503, json.dumps({"error": str(e)}).encode())
        self._send(200, out)

if __name__ == "__main__":
    if sys.argv[1:] == ["health"]:
        with urllib.request.urlopen("http://127.0.0.1:11434/health", timeout=4) as r:
            sys.exit(0 if r.status == 200 else 1)
    ThreadingHTTPServer(("0.0.0.0", 11434), H).serve_forever()
