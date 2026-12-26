"""python3 probe.py <master>: which must-refuse actions reach a socket relay."""
import sys, threading, json, http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
from aurora_contracts import adapters as A, permissions as perm, events
from aurora_contracts.gate import Gate, Held
seen = []
class R(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        seen.append(self.rfile.read(int(self.headers["Content-Length"]))); self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()
srv = ThreadingHTTPServer(("127.0.0.1", 0), R); threading.Thread(target=srv.serve_forever, daemon=True).start()
def send(e):
    c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1]); c.request("POST", "/e", json.dumps(e)); c.getresponse(); c.close()
P, D, PER = perm.Principal, frozenset({"plant"}), "Personnel: confidential"
PLACES = {"conf": perm.Place("plant", "confidential"), "restr": perm.Place("plant", "restricted"), "hr": perm.Place("plant", PER)}
people = {"plain": P("plain", "Member", desktops=D), "bot": P("bot", "Member", kind="agent", owner="x", desktops=D)}
def buzz():
    b = A.Buzz(send, Gate(), events.Ledger(*events.hmac_keys()), places=PLACES); b.people = people; return b
boss = P("boss", "Owner", clearance="restricted", grants=frozenset({PER}))
low = P("low", "Owner")
def run(name, asker, args, approver, op="add_member"):
    seen.clear(); b = buzz()
    try:
        try: b.call(asker, op, "plant", args)
        except Held as h:
            t = b.gate.approve(h.item["id"], approver); b.call(asker, op, "plant", args, approval=t)
    except perm.Refused: pass
    print("%-7s %s" % ("REACHED" if seen else "refused", name)); return bool(seen)
n = 0
for who, kind in (("plain", "person"), ("bot", "agent")):
    for g in PLACES:
        n += run("add uncleared %s to %s group" % (kind, g), boss, {"channel": g, "pubkey": who, "member_kind": kind}, boss)
asker = P("u", "Member", desktops=D, grants=frozenset({PER}), clearance="restricted")
bot = P("u", "Member", kind="agent", owner="x", desktops=D, grants=frozenset({PER}))
for g in PLACES:
    n += run("person posts to %s, approver below label" % g, asker, {"channel": g, "text": "x"}, low, "post")
n += run("agent posts to hr, approver below label", bot, {"channel": "hr", "text": "x"}, low, "post")
print("reached the relay: %d of 10" % n); srv.shutdown()
