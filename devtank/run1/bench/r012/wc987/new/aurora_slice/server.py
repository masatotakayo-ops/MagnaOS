"""Serves the unchanged mockup plus bridge.js, and the slice's three calls. Loopback only, and every
request passes front() first."""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from aurora_contracts import permissions as perm
from aurora_contracts.job import BadMove
from .flow import Slice

HERE = os.path.dirname(os.path.abspath(__file__))


DEMO_TIMERS = (b"setTimeout(()=>toast('Decision due 08:40'",
               b"setTimeout(()=>{ if(st.nstate.brief) return; toast('Evolve noticed something'")


def page(mockup, keep_demo=False):
    """The mockup's code sits in one JavaScript block, so only AUR is visible to a separate script.
    The served copy gets bridge.js at the end of that block; the file on disk is not touched."""
    html = open(mockup, "rb").read()
    for timer in DEMO_TIMERS:       # two demo pop-ups that emit decision.needed with no id
        if timer not in html:
            raise RuntimeError("a demo timer to switch off was not found")
        if not keep_demo:
            html = html.replace(timer, b"void(" + timer[len(b"setTimeout("):])
    head, mark, tail = html.rpartition(b"\n}\n\n</script>")
    if not mark:
        raise RuntimeError("the mockup's closing block was not found")
    return head + b"\n" + open(os.path.join(HERE, "bridge.js"), "rb").read() + mark + tail


# The deny-by-default front of the slice: each route names the effect a caller must be allowed.
DESKTOP, LABEL = "plant", "internal"     # where the slice's one job lives, and what its mail is
ROUTES = {("GET", "/"): "read", ("GET", "/state"): "read",
          ("POST", "/ask"): "send", ("POST", "/decide"): "send"}

def front(method, path, authorization, verify):
    """-> (status, Principal). Anything but 200 stops here, before the slice or the body is read.
    verify turns a token into a Principal or raises Refused; without one, nobody is signed in."""
    scheme, _, token = (authorization or "").partition(" ")
    try:
        if scheme != "Bearer" or verify is None:
            raise perm.Refused("not signed in")
        p = verify(token)
    except perm.Refused:
        return 401, None
    if (method, path) not in ROUTES:
        return 404, None
    try:
        if p.kind != "person":
            raise perm.Refused("this slice is for people")
        perm.check(p, ROUTES[method, path], DESKTOP, data_class=LABEL)
    except perm.Refused:
        return 403, None
    return 200, p


def make(port=0, mockup=None, verify=None):
    mockup = mockup or os.path.join(HERE, "..", "mockup.html")
    app = Slice()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, kind="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _ours(self):
            return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

        def _enter(self, method, path):
            status, p = front(method, path, self.headers.get("Authorization"), verify)
            if p is None:
                self._send(status, b"{}")
            return p

        def do_GET(self):
            u = urlparse(self.path)
            if not self._ours():
                return self._send(403, b"{}")
            if not self._enter("GET", u.path):
                return
            if u.path == "/":
                return self._send(200, page(mockup), "text/html")
            if u.path == "/state":
                try:
                    after = int(parse_qs(u.query).get("after", ["-1"])[0])
                except ValueError:
                    return self._send(409, b"{}")
                return self._send(200, json.dumps(app.state(after)).encode())

        def do_POST(self):
            if not self._ours() or self.headers.get("Content-Type") != "application/json":
                return self._send(403, b"{}")
            p = self._enter("POST", self.path)
            if not p:
                return
            try:
                a = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path == "/ask":
                    app.ask(a["text"], p)
                elif self.path == "/decide":
                    app.decide(a["id"], a["decision"], p)
            except (perm.Refused, BadMove, KeyError, ValueError) as e:
                return self._send(409, json.dumps({"error": str(e)}).encode())
            self._send(200, b"{}")

    s = HTTPServer(("127.0.0.1", port), H)
    s.app = app
    return s
