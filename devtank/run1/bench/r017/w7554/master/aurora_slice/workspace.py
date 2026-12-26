"""Several desktops in one server: one Slice per desktop (its own job, Decide board, signed Ledger,
budget, and lock), and one door that picks the desktop from the signed-in Principal. A call reaches
a desktop only if the person may read it; an item or job is addressed as (desktop, id)."""
import json, os, re, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from aurora_contracts import identity, permissions as perm
from aurora_contracts.job import BadMove
from .core import Slice
from .server import HERE, page

# Sentences that act on one desktop's job or board. Any other sentence is a setting or a status.
ONE_DESKTOP = re.compile(r"^(approve|start the worker|send it to|deny|refuse|reject|do not send it|run it again|chase)\b", re.I)

class Workspace:
    def __init__(self, stories, root):
        self.desks, self.locks = {}, {}
        witness = os.environ.get("AURORA_WITNESS")
        for story in stories:
            d = story["desktop"]
            if d in self.desks or not re.fullmatch(r"[a-z0-9-]+", d):
                raise ValueError("desktop names are unique and plain: %r" % d)
            if witness:                          # one witness folder per Ledger, or the second is refused
                os.environ["AURORA_WITNESS"] = os.path.join(witness, d)
            try:
                self.desks[d], self.locks[d] = Slice(story, os.path.join(root, d)), threading.RLock()
            finally:
                if witness:
                    os.environ["AURORA_WITNESS"] = witness

    def mine(self, p):
        """The desktops this person may read."""
        out = []
        for d in self.desks:
            try:
                perm.check(p, "read", d, data_class="internal")
                out.append(d)
            except perm.Refused:
                pass
        return out

    def desktop_for(self, p, named=None):
        """An unknown desktop and another person's desktop get the same answer."""
        allowed = self.mine(p)
        if named is not None:
            if named not in allowed:
                raise perm.Refused("not on desktop %s" % named)
            return named
        if len(allowed) != 1:
            raise perm.Refused("name a desktop" if allowed else "you have no desktop here")
        return allowed[0]

    def say(self, text, p, desktop=None):
        allowed = self.mine(p)
        # an Owner or Admin who names no desktop sets or reads all of theirs (air-gap must not miss one)
        if desktop is None and len(allowed) > 1 and p.role in ("Owner", "Admin") \
                and not ONE_DESKTOP.match(" ".join(str(text).split())):
            said = []
            for d in allowed:
                with self.locks[d]:
                    said.append("%s: %s" % (d, self.desks[d].say(text, p, d)))
            return " || ".join(said)
        d = self.desktop_for(p, desktop)
        with self.locks[d]:
            return self.desks[d].say(text, p, d)

def state(app, desktop, after):
    job = next(reversed(app.jobs.values()), None)
    return {"desktop": desktop,
            "job": job and {"id": job.id, "state": job.state, "evidence": job.evidence},
            "text": app.plan[job.id]["text"] if job else "",
            "open": list(app.board.decide),
            "refuse_only": [i for i in app.board.decide if not app.approvable(i)], "sent": len(app.buzz_mock.log),
            "chain_ok": app.ledger.check(),
            "events": [e for e in app.ledger.feed()
                       if e["seq"] > after and e["desktop"] in (desktop, "workspace")]}

def make(port, realm, keys, stories, root):
    """realm has .issuer and .audience; keys comes from identity.load_jwks. Loopback only, as server.py."""
    space = Workspace(stories, root)

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, kind="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _say_no(self, code, why):
            self._send(code, json.dumps({"error": str(why)}).encode())

        def _who(self):
            if self.headers.get("Host", "").split(":")[0] not in ("127.0.0.1", "localhost"):
                return self._say_no(403, "not this host")
            scheme, _, token = self.headers.get("Authorization", "").partition(" ")
            try:
                p = identity.authenticate(token if scheme == "Bearer" else "", keys,
                                          realm.issuer, realm.audience, time.time())
            except perm.Refused as e:
                return self._say_no(401, e)
            if p.kind != "person":
                return self._say_no(403, "people only")
            if not space.mine(p):
                return self._say_no(403, "you have no desktop here")
            return p

        def do_GET(self):
            u = urlparse(self.path)
            p = self._who()
            if p is None:
                return
            if u.path == "/":
                return self._send(200, page(os.path.join(HERE, "mockup.html")), "text/html")
            if u.path != "/state":
                return self._say_no(404, "no such path")
            q = parse_qs(u.query)
            try:
                d = space.desktop_for(p, q.get("desktop", [None])[0])
                after = int(q.get("after", ["-1"])[0])
            except (perm.Refused, ValueError) as e:
                return self._say_no(403, e)
            with space.locks[d]:
                body = json.dumps(state(space.desks[d], d, after)).encode()
            self._send(200, body)

        def do_POST(self):
            p = self._who()
            if p is None:
                return
            if self.headers.get("Content-Type") != "application/json":
                return self._say_no(403, "JSON only")
            if self.path not in ("/ask", "/decide", "/say"):
                return self._say_no(404, "no such path")
            reply = {}
            try:
                a = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                named = a.get("desktop")
                if named is not None and named not in space.mine(p):
                    return self._say_no(403, "not on desktop %s" % named)
                if self.path == "/say":
                    reply = {"said": space.say(a["text"], p, named)}
                else:
                    d = space.desktop_for(p, named)
                    with space.locks[d]:
                        app = space.desks[d]
                        if self.path == "/ask":
                            app.ask(a["text"], p, d)
                        else:
                            {"approve": app.approve, "deny": app.deny}[a["decision"]](a["id"], p)
            except (perm.Refused, BadMove, KeyError, TypeError, ValueError, AttributeError) as e:
                return self._say_no(409, e)
            self._send(200, json.dumps(reply).encode())

    s = ThreadingHTTPServer(("127.0.0.1", port), H)
    s.space = space
    return s
