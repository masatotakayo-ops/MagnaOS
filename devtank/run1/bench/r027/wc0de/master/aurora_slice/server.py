"""Serves the unchanged mockup plus bridge.js, and the slice's calls. Loopback only.
Every endpoint, the page included, needs a signed-in token for the slice's desktop: token ->
identity.authenticate (the G2 front door) -> Principal -> permissions -> engine."""
import json, os, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from aurora_contracts import identity, permissions as perm
from aurora_contracts.job import BadMove
from . import board, brand, web
from .core import Slice, load_story
from .mocks import MockRealm

HERE = os.path.dirname(os.path.abspath(__file__))
DEMO_TIMERS = (b"setTimeout(()=>toast('Decision due 08:40'",
               b"setTimeout(()=>{ if(st.nstate.brief) return; toast('Evolve noticed something'")
GETS, POSTS = ("/", "/state"), ("/ask", "/decide", "/say")

def page(mockup, bridge=True):
    """The mockup's code sits in one JavaScript block, so the served copy gets bridge.js at the end of
    that block, and two demo pop-ups (decision.needed with no id) are switched off. The file is not edited."""
    html = open(mockup, "rb").read()
    for timer in DEMO_TIMERS:
        if timer not in html:
            raise RuntimeError("a demo timer to switch off was not found")
        html = html.replace(timer, b"void(" + timer[len(b"setTimeout("):])
    head, mark, tail = html.rpartition(b"\n}\n\n</script>")
    if not mark:
        raise RuntimeError("the mockup's closing block was not found")
    live = (open(os.path.join(HERE, "bridge.js"), "rb").read() + b"\n"
            + open(os.path.join(HERE, "team.js"), "rb").read()) if bridge else b""
    return brand.brand(head + b"\n" + live + mark + tail)

def make(port=0, story=None, folder=None):
    story = story or load_story()
    app = Slice(story, folder)
    realm = MockRealm()                     # MOCK Keycloak: it issues, identity.py checks
    keys = identity.load_jwks(realm.jwks, {identity.thumbprint(k) for k in realm.jwks["keys"]})
    desktop = story["desktop"]

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, kind="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            if kind == "text/html":
                self.send_header("Content-Security-Policy", brand.CSP)
            self.end_headers()
            self.wfile.write(body)

        def _say_no(self, code, why):
            self._send(code, json.dumps({"error": str(why)}).encode())

        def _who(self):
            """The Principal, or None after answering 401 or 403."""
            if self.headers.get("Host", "").split(":")[0] not in ("127.0.0.1", "localhost"):
                return self._say_no(403, "not this host")
            scheme, _, token = self.headers.get("Authorization", "").partition(" ")
            try:
                p = identity.authenticate(token if scheme == "Bearer" else "", keys,
                                          realm.issuer, realm.audience, time.time())
            except perm.Refused as e:
                return self._say_no(401, e)
            try:
                if p.kind != "person":       # E0071: agents have no browser
                    raise perm.Refused("people only")
                perm.check(p, "read", desktop, data_class="internal")   # state shows message bodies
            except perm.Refused as e:
                return self._say_no(403, e)
            return p

        def do_GET(self):
            u = urlparse(self.path)
            got = brand.font(u.path) or web.artwork(u.path)    # no data in these: no sign-in
            if got and self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost"):
                return self._send(200, *got)
            p = self._who()
            if p is None:
                return
            if u.path == "/":
                return self._send(200, page(os.path.join(HERE, "mockup.html")), "text/html")
            if u.path == "/board":
                after = int(parse_qs(u.query).get("after", ["-1"])[0])
                return self._send(200, json.dumps(board.board(app, after=after, person=p)).encode())
            if u.path == "/state":
                after = int(parse_qs(u.query).get("after", ["-1"])[0])
                return self._send(200, json.dumps(self.state(after)).encode())
            self._say_no(404, "no such path")

        def state(self, after):
            job = next(reversed(app.jobs.values()), None)
            return {"job": job and {"id": job.id, "state": job.state, "evidence": job.evidence},
                    "text": app.plan[job.id]["text"] if job else "",
                    "open": list(app.board.decide),
                    "refuse_only": [i for i in app.board.decide if not app.approvable(i)], "sent": len(app.buzz_mock.log),
                    "chain_ok": app.ledger.check(),
                    "events": [e for e in app.ledger.feed()
                               if e["seq"] > after and e["desktop"] in (desktop, "workspace")]}

        def do_POST(self):
            p = self._who()
            if p is None:
                return
            if self.headers.get("Content-Type") != "application/json":
                return self._say_no(403, "JSON only")
            if self.path not in POSTS:
                return self._say_no(404, "no such path")
            reply = {}
            try:
                a = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path == "/ask":
                    app.ask(a["text"], p)
                elif self.path == "/say":
                    reply = {"said": app.say(a["text"], p)}
                else:
                    {"approve": app.approve, "deny": app.deny}[a["decision"]](a["id"], p)
            except (perm.Refused, BadMove, KeyError, TypeError, ValueError) as e:
                return self._say_no(409, e)
            self._send(200, json.dumps(reply).encode())

    s = HTTPServer(("127.0.0.1", port), H)
    s.app, s.realm = app, realm
    return s
