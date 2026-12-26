"""STAND-IN model for the cloud (no GPU): the two Ollama calls the smoke test makes."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._send(200, {"models": [{"name": "stand-in:latest"}]}) if self.path == "/api/tags" else self._send(404, {})

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self._send(200, {"response": "ready", "done": True}) if self.path == "/api/generate" else self._send(404, {})

HTTPServer(("0.0.0.0", 11434), H).serve_forever()
