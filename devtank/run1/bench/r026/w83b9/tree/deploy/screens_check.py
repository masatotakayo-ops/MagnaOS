"""Host side. screens_check.py <project> [shot folder]: Work, Decide, and Ledger in a real browser.
As ask_browser.py (Node Playwright, container addresses reachable, so Linux). Original note: (needs Node Playwright; container addresses must be reachable, so Linux):
  python3 deploy/ask_browser.py <project>
A person types a question in the served page's Ask box. The job must show in Work, the answer on screen,
and the entries in the desktop's Ledger. There is no sign-in screen yet: the test sends Lena's token."""
import hashlib, json, os, socket, subprocess, sys, threading, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1]
ENV = dict(l.strip().split("=", 1) for l in open(os.path.join(HERE, ".env")))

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
            b = socket.create_connection(target)
            threading.Thread(target=pipe, args=(a, b), daemon=True).start()
            threading.Thread(target=pipe, args=(b, a), daemon=True).start()
    threading.Thread(target=serve, daemon=True).start()
    return s.getsockname()[1]

base = "http://127.0.0.1:%d" % forward((ip("slice"), 8765))
npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
sys.exit(subprocess.run(["node", os.path.join(HERE, os.environ.get("CHECK_JS", "screens_check.js")), base, os.environ.get("STAGING_PASSWORD") or ENV["STAGING_PASSWORD"],   # a wizard-built realm has its own
                        
                         sys.argv[2] if len(sys.argv) > 2 else ""], timeout=280,
                        env=dict(os.environ, NODE_PATH=npm)).returncode)
