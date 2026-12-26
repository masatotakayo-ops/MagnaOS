"""Applies the repair to a copy of E0064 (bench/r011/w389f). Every anchor must occur exactly once."""
import sys, os
root = sys.argv[1]

def sub(path, old, new):
    p = os.path.join(root, path)
    s = open(p).read()
    assert s.count(old) == 1, (path, old)
    open(p, "w").write(s.replace(old, new))

S = "aurora_slice/server.py"
sub(S, '"""Serves the unchanged mockup plus bridge.js, and the slice\'s three calls. Loopback only."""',
    '"""Serves the unchanged mockup plus bridge.js, and the slice\'s three calls. Loopback only, and every\nrequest passes front() first."""')
sub(S, 'def make(port=0, mockup=None):\n', '''# The deny-by-default front of the slice: each route names the effect a caller must be allowed.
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
''')
sub(S, '''        def do_GET(self):''', '''        def _enter(self, method, path):
            status, p = front(method, path, self.headers.get("Authorization"), verify)
            if p is None:
                self._send(status, b"{}")
            return p

        def do_GET(self):''')
sub(S, '''                return self._send(403, b"{}")
            if u.path == "/":''', '''                return self._send(403, b"{}")
            if not self._enter("GET", u.path):
                return
            if u.path == "/":''')
sub(S, '''                after = int(parse_qs(u.query).get("after", ["-1"])[0])
                return self._send(200, json.dumps(app.state(after)).encode())
            self._send(404, b"{}")''', '''                try:
                    after = int(parse_qs(u.query).get("after", ["-1"])[0])
                except ValueError:
                    return self._send(409, b"{}")
                return self._send(200, json.dumps(app.state(after)).encode())''')
sub(S, '''                return self._send(403, b"{}")
            try:
                a = json.loads''', '''                return self._send(403, b"{}")
            p = self._enter("POST", self.path)
            if not p:
                return
            try:
                a = json.loads''')
sub(S, '''                    app.ask(a["text"])''', '''                    app.ask(a["text"], p)''')
sub(S, '''                    app.decide(a["id"], a["decision"])
                else:
                    return self._send(404, b"{}")''', '''                    app.decide(a["id"], a["decision"], p)''')

F = "aurora_slice/flow.py"
sub(F, "and sign-in are MOCKS;", "and token issuer are MOCKS;")
sub(F, '"sign-in: one fixed Owner, not Keycloak"', '"sign-in: RS256 tokens from a mock realm, not Keycloak"')
sub(F, '        self.owner = perm.Principal("olga", "Owner", clearance="restricted")\n', '')
sub(F, "    def ask(self, text):", "    def ask(self, text, p):")
sub(F, '"WO-S%d" % self.n, self.owner.id,', '"WO-S%d" % self.n, p.id,')
sub(F, 'j, self.owner, "nora")', 'j, p, "nora")')
sub(F, "    def decide(self, item_id, decision):", "    def decide(self, item_id, decision, approver):")
sub(F, "self.bridge.decide(item_id, self.owner, decision=decision)", "self.bridge.decide(item_id, approver, decision=decision)")

M = "aurora_slice/__main__.py"
sub(M, "from .server import make\n", "from .mockrealm import token, verify\nfrom .server import make\n")
sub(M, "else 8765)\n", "else 8765, verify=verify)\n")
sub(M, 'print("Open http://127.0.0.1:%d/?noboot  then press Ctrl K and type a request." % s.server_port, flush=True)',
    'print("Open http://127.0.0.1:%d/?noboot with the header below on every request." % s.server_port)\nprint("Authorization: Bearer " + token("lena", "Member"), flush=True)')

T = "test_l3.py"
sub(T, "from aurora_slice.server import make\n", "from aurora_slice.mockrealm import token, verify\nfrom aurora_slice.server import make\n")
sub(T, "    s = make(0)\n", "    s = make(0, verify=verify)\n")
sub(T, '"http://127.0.0.1:%d" % s.server_port, mode], capture_output=True, text=True, timeout=120)',
    '"http://127.0.0.1:%d" % s.server_port, mode], capture_output=True, text=True, timeout=120,\n                           env=dict(os.environ, AURORA_TOKEN=token("lena", "Member")))')

B = "aurora_slice/browser_check.js"
sub(B, "const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1440,height:900}}); const errors=[];",
    "const auth={Authorization:'Bearer '+process.env.AURORA_TOKEN};   // stands in for the shell that signs the person in\n const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1440,height:900},extraHTTPHeaders:auth}); const errors=[];")
s = open(os.path.join(root, B)).read()
assert s.count("await (await fetch(url+'/state')).json()") == 2
open(os.path.join(root, B), "w").write(s.replace("fetch(url+'/state')", "fetch(url+'/state',{headers:auth})"))
