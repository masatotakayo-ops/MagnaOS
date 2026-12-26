"""usage: demo.py <contracts copy> <resolve binary>. Drives one AgentVerse adapter over a socket."""
import subprocess, sys, tempfile, threading
from http.server import ThreadingHTTPServer
sys.path[:0] = [sys.argv[1], sys.argv[1] + "/tests"]
import test_front_http as t
from aurora_contracts import adapters as A, events, permissions as perm
from aurora_contracts.front import front_call, http_transport
from aurora_contracts.gate import Gate

s = ThreadingHTTPServer(("127.0.0.1", 0), t.Handler); s.seen = []
threading.Thread(target=s.serve_forever, daemon=True).start()
root = tempfile.mkdtemp()
ad = A.AgentVerse(http_transport("http://127.0.0.1:%d" % s.server_port), Gate(),
                  events.Ledger(*events.hmac_keys()), lambda n: root)

def go(label, tok, op, args):
    before = len(s.seen)
    try:
        front_call(ad, tok, t.verify, op, "plant", args)
        out = "ALLOWED"
    except perm.Refused as e:
        out = "REFUSED (%s)" % e
    got = s.seen[before:]
    print("%-24s %s | mock saw %d" % (label, out, len(got)) + "".join(" | %s %s %r -> %d" % r for r in got))
    return got

go("no caller", None, "list_projects", {})
go("forged signature", t.token(key=t.FORGER), "list_projects", {})
go("Viewer write_file", t.token("Viewer"), "write_file", t.WRITE)
go("Owner list_projects", t.token(), "list_projects", {})
go("Owner write_file", t.token(), "write_file", t.WRITE)
for path in (" /etc/cron.d/x", "~/.claude/settings.json"):
    if go("write %r" % path, t.token(), "write_file", dict(t.WRITE, path=path)):
        r = subprocess.run([sys.argv[2], path], capture_output=True, text=True, env={"HOME": "/home/coder"})
        print("    real agentd resolve() opens: " + r.stdout.strip() + "   (project folder: %s)" % root)
s.shutdown()
