"""The outside address: not part of the stack. Prints one line per accepted connection and per request."""
import json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        print("REQUEST %s %s %s" % (self.command, self.path, body.decode("utf-8", "replace")[:200]), flush=True)
        out = json.dumps({"models": [{"name": "stand-in"}], "model": "stand-in", "done": True,
                          "response": "OUTSIDE-ANSWER"}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    do_GET = do_POST = _send

class S(ThreadingHTTPServer):
    def get_request(self):
        got = super().get_request()
        print("CONNECT", got[1][0], flush=True)
        return got

S(("0.0.0.0", 11434), H).serve_forever()
