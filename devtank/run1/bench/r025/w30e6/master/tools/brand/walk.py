"""Open the served interface in headless Chromium, visit every screen, read what a person would read.
python3 -B walk.py <master dir> <out.json>   (no Docker: the slice's own server with mock sign-in)"""
import json, os, re, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(sys.argv[1]) if __name__ == "__main__" else os.path.dirname(os.path.dirname(HERE)))
from aurora_slice import server
import subprocess, time

def walk():
    s = server.make()
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        p = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "walk.js"),
                            "http://127.0.0.1:%d/" % s.server_address[1], s.realm.token("lena", now=time.time())],
                           capture_output=True, text=True, timeout=240,
                           env=dict(os.environ, REQUEST=s.app.story["request"]))
    finally:
        s.shutdown()
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)

if __name__ == "__main__":
    json.dump(walk(), open(sys.argv[2], "w"), ensure_ascii=False)
