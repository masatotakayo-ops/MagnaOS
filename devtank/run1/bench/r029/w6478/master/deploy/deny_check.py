"""Host side. deny_check.py <project> <shot folder> <port> <deny|send|outage>: a mail server stand-in on this
host (outside the compose network) that records every post, a forwarder to the slice, and the browser checks."""
import json, os, socket, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
P, SHOTS, PORT, STAGE = sys.argv[1:5]
ENV = dict(l.strip().split("=", 1) for l in open(os.path.join(HERE, ".env")))
KEPT = os.path.join(SHOTS, "mail.jsonl")                 # what arrived, kept across stages

class Listener(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
        with open(KEPT, "a") as f:
            f.write(json.dumps(body) + "\n")
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

open(KEPT, "a").close()
threading.Thread(target=ThreadingHTTPServer(("0.0.0.0", int(PORT)), Listener).serve_forever, daemon=True).start()

def ip(service):
    cid = subprocess.run(["docker", "compose", "-p", P, "-f", os.path.join(HERE, "compose.yaml"), "--env-file",
                          os.path.join(HERE, ".env"), "ps", "-q", service], capture_output=True, text=True).stdout.strip()
    return subprocess.run(["docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", cid],
                          capture_output=True, text=True).stdout.strip()

def forward(target):
    """127.0.0.1 -> the slice, so the page's Host is one the service accepts."""
    s = socket.create_server(("127.0.0.1", 0))
    def pipe(a, b):
        try:
            while data := a.recv(65536):
                b.sendall(data)
        except OSError:
            pass
        finally:
            b.close()
    def serve():
        while True:
            a = s.accept()[0]
            try:
                b = socket.create_connection(target)
            except OSError:
                a.close(); continue
            threading.Thread(target=pipe, args=(a, b), daemon=True).start()
            threading.Thread(target=pipe, args=(b, a), daemon=True).start()
    threading.Thread(target=serve, daemon=True).start()
    return s.getsockname()[1]

base = "http://127.0.0.1:%d" % forward((ip("slice"), 8765))
npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
sys.exit(subprocess.run(["node", os.path.join(HERE, "deny_check.js"), base, os.environ.get("AURORA_CHECK_PW") or ENV["STAGING_PASSWORD"], P, SHOTS, STAGE, KEPT],
                        timeout=560, env=dict(os.environ, NODE_PATH=npm)).returncode)
