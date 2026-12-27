"""python3 local.py <tree> <node script> [args]: the single test server of a tree (stand-ins), then a browser."""
import json, os, subprocess, sys, threading, time, urllib.request
sys.path.insert(0, os.path.abspath(sys.argv[1])); sys.dont_write_bytecode = True
from aurora_slice.server import make
from aurora_slice.core import load_story
story = load_story(None)
srv = make(0, story); threading.Thread(target=srv.serve_forever, daemon=True).start()
now = time.time()
toks = {"lena": srv.realm.token("lena", now=now), "mo": srv.realm.token("mo", now=now),
        "vic": srv.realm.token("vic", role="Viewer", now=now), "ada": srv.realm.token("ada", role="Admin", now=now)}
npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
env = dict(os.environ, NODE_PATH=npm, BASE="http://127.0.0.1:%d" % srv.server_port, TOKS=json.dumps(toks))
sys.exit(subprocess.run(["node"] + sys.argv[2:], env=env, timeout=int(os.environ.get("LT","250"))).returncode)
