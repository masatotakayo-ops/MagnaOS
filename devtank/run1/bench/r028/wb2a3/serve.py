"""serve.py <master> <cmd...>: serve the slice of <master> on a free loopback port with no Docker, run cmd with BASE and TOKEN."""
import os, subprocess, sys, threading, time
root = os.path.abspath(sys.argv[1]); sys.path.insert(0, root)
from aurora_slice.core import load_story
from aurora_slice.server import make
story = load_story(None); srv = make(0, story)
threading.Thread(target=srv.serve_forever, daemon=True).start()
tok = srv.realm.token(story["person"]["id"], now=time.time())
npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
sys.exit(subprocess.run(sys.argv[2:], env=dict(os.environ, BASE="http://127.0.0.1:%d" % srv.server_port, TOKEN=tok, NODE_PATH=npm)).returncode)
