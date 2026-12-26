"""The AgentVerse adapter over a real socket, against a mock cloudd with the pinned route table.
Like the real cloudd, the mock asks nobody who they are: every refusal here is AURORA's."""
import base64, hashlib, json, os, random, re, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import pytest
from aurora_contracts import adapters as A, permissions as perm
from aurora_contracts.front import _SHA256, front_call, http_transport, verify_token
from aurora_contracts.gate import Gate

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "cloudd_routes.json")) as f:
    ROUTES = list(json.load(f).items())
NOW, ISS, AUD = 1_000_000.0, "https://id.example/realms/acme", "aurora"

def _prime(rng, bits):
    while True:
        p = rng.getrandbits(bits) | (1 << (bits - 1)) | (1 << (bits - 2)) | 1
        if p % 65537 != 1 and all(pow(rng.randrange(2, p - 1), p - 1, p) == 1 for _ in range(12)):
            return p

def _key(seed):
    rng = random.Random(seed)            # test key only
    p, q = _prime(rng, 512), _prime(rng, 512)
    return p * q, 65537, pow(65537, -1, (p - 1) * (q - 1))

REALM, FORGER = _key(1), _key(2)
KEYS = {"k1": REALM[:2]}

def enc(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def token(role="Owner", key=REALM, head=None, **claims):
    c = dict({"iss": ISS, "aud": AUD, "sub": role.lower(), "typ": "Bearer", "exp": NOW + 60,
              "realm_access": {"roles": [role]}, "aurora_desktops": ["plant"]}, **claims)
    msg = enc(json.dumps(head or {"alg": "RS256", "kid": "k1"}).encode()) + "." + enc(json.dumps(c).encode())
    n, _, d = key
    tail = _SHA256 + hashlib.sha256(msg.encode()).digest()
    em = b"\x00\x01" + b"\xff" * (128 - len(tail) - 3) + b"\x00" + tail
    return msg + "." + enc(pow(int.from_bytes(em, "big"), d, n).to_bytes(128, "big"))

def hs256_with_the_public_key():
    """The classic confusion: sign with HMAC, using the published key as the secret."""
    import hmac
    msg = enc(b'{"alg":"HS256","kid":"k1"}') + "." + token().split(".")[1]
    secret = json.dumps({"n": REALM[0], "e": REALM[1]}).encode()
    return msg + "." + enc(hmac.new(secret, msg.encode(), hashlib.sha256).digest())

def verify(t):
    return verify_token(t, KEYS, ISS, AUD, NOW)

def test_area_grants_come_from_the_token():
    who = verify(token("Member", aurora_grants=["Personnel: confidential"]))
    assert who.grants == frozenset({"Personnel: confidential"})
    assert verify(token("Member")).grants == frozenset()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def serve(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        path = self.path.split("?")[0]
        status = 404
        for route, methods in ROUTES:
            if re.fullmatch(re.sub(r"\{\*?\w+\}", "[^/]+", route), path):
                status = 200 if self.command in methods else 405
                if status == 200:
                    break
        self.server.seen.append((self.command, self.path, body, status))
        self.send_response(status)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"[]")

    do_GET = do_POST = do_PUT = do_DELETE = serve

@pytest.fixture
def mock():
    s = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    s.seen = []
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield s
    s.shutdown(); s.server_close()

@pytest.fixture
def ad(mock, ledger, tmp_path):
    return A.AgentVerse(http_transport("http://127.0.0.1:%d" % mock.server_port), Gate(), ledger,
                        lambda n: str(tmp_path))

WRITE = {"name": "p", "path": "a.txt", "content": "hello\n"}

def refused(ad, mock, tok, op, args, desktop="plant"):
    with pytest.raises(perm.Refused) as e:
        front_call(ad, tok, verify, op, desktop, args)
    assert mock.seen == [], "the request reached cloudd"
    return str(e.value)

def test_no_caller_is_refused_before_cloudd(ad, mock):
    for tok in (None, ""):
        assert refused(ad, mock, tok, "list_projects", {}) == "not signed in"

@pytest.mark.parametrize("bad", [
    token(key=FORGER),                                        # signed by someone else
    token()[:-6] + "AAAAAA",                                  # signature altered
    ".".join([token("Viewer").split(".")[0], token().split(".")[1], token("Viewer").split(".")[2]]),
    enc(b'{"alg":"none","kid":"k1"}') + "." + token().split(".")[1] + ".",
    token(head={"alg": "HS256", "kid": "k1"}),
    token(head={"alg": "RS256", "kid": "other"}),
    token(exp=NOW), token(aud="other-app"), token(iss="https://elsewhere"),
    token(realm_access={"roles": ["Viewer", "Owner"]}), token(realm_access={"roles": []}),
    hs256_with_the_public_key(), token(realm_access={}), token(realm_access={"roles": ["offline_access"]}),
    "not-a-token",
])
def test_forged_token_is_refused_before_cloudd(ad, mock, bad):
    assert refused(ad, mock, bad, "list_projects", {}) == "token not accepted"

def test_viewer_cannot_write(ad, mock):
    for op, args in (("write_file", WRITE), ("delete_project", {"name": "p"}),
                     ("prompt", {"name": "p", "session": "s", "content": "hi"})):
        assert "Viewer may not" in refused(ad, mock, token("Viewer"), op, args)

def test_owner_reads_and_file_bytes_arrive_unchanged(ad, mock):
    front_call(ad, token(), verify, "list_projects", "plant")
    front_call(ad, token(), verify, "read_file", "plant", {"name": "p", "path": "a.txt"})
    front_call(ad, token(), verify, "write_file", "plant", WRITE)
    assert mock.seen == [("GET", "/api/projects", b"", 200),
                         ("GET", "/api/projects/p/fs/file?path=a.txt", b"", 200),
                         ("PUT", "/api/projects/p/fs/file?path=a.txt", b"hello\n", 200)]

@pytest.mark.parametrize("path", [" /etc/passwd", "\t/home/x/.ssh/authorized_keys", "\n/tmp/x",
                                  "\u00a0/tmp/x", "~", "~/.claude/settings.json", " ~/x"])
def test_path_that_agentd_would_rewrite_is_refused(ad, mock, path):
    refused(ad, mock, token(), "write_file", dict(WRITE, path=path))

def test_every_adapter_request_matches_a_pinned_route():
    for op, (method, path) in A.AgentVerse.HTTP.items():
        assert any(r == path.replace("{session}", "{id}") and method in m for r, m in ROUTES), op

@pytest.mark.parametrize("link,target,path", [
    ("out.txt", "{out}/new.txt", "out.txt"),              # dangling link to a file not yet there
    ("here", "{out}", "here/new.txt"),                    # link to a folder outside
    ("deep", "../outside/gone/new.txt", "deep"),          # dangling, relative
    ("a", "b", "a"),                                      # chain that ends outside
])
def test_a_link_out_of_the_project_is_refused_before_cloudd(mock, ledger, tmp_path, link, target, path):
    root, out = tmp_path / "project", tmp_path / "outside"
    root.mkdir(); out.mkdir()
    if link == "a":
        os.symlink(str(out / "gone"), root / "b")
    os.symlink(target.format(out=out), root / link)
    ad = A.AgentVerse(http_transport("http://127.0.0.1:%d" % mock.server_port), Gate(), ledger, lambda n: str(root))
    for op in ("write_file", "read_file"):
        args = {"name": "p", "path": path}
        if op == "write_file":
            args["content"] = "x"
        assert "leaves the project" in refused(ad, mock, token(), op, args)

def test_a_link_inside_the_project_still_works(mock, ledger, tmp_path):
    os.symlink("real.txt", tmp_path / "alias")
    ad = A.AgentVerse(http_transport("http://127.0.0.1:%d" % mock.server_port), Gate(), ledger, lambda n: str(tmp_path))
    front_call(ad, token(), verify, "write_file", "plant", {"name": "p", "path": "alias", "content": "x"})
    assert [s[2] for s in mock.seen] == [b"x"]

def test_a_second_spelling_of_a_good_signature_is_refused(ad, mock):
    head, body, sig = token().split(".")
    padded = enc(b"\x00" + base64.urlsafe_b64decode(sig + "=="))   # same number, one byte longer
    assert refused(ad, mock, ".".join((head, body, padded)), "list_projects", {}) == "token not accepted"
