"""RS256 front door, then the AgentVerse adapter over a socket: refused tokens never reach an adapter.
Test keys are generated from a seed here; they protect nothing."""
import base64, hashlib, hmac, json, random
import pytest
import mock_cloudd
from aurora_contracts import identity, permissions as perm
from aurora_contracts.adapters import AgentVerse

NOW, ISS, AUD = 1000.0, "https://id.example/realms/acme", "aurora"
_SMALL = [p for p in range(3, 2000, 2) if all(p % q for q in range(3, int(p ** .5) + 1, 2))]

def _prime(rng, bits):
    while True:
        p = rng.getrandbits(bits) | (3 << (bits - 2)) | 1
        if p % 65537 != 1 and all(p % q for q in _SMALL) and all(pow(a, p - 1, p) == 1 for a in (2, 3, 5)):
            return p

def _rsa(seed, bits=2048):
    rng = random.Random(seed)
    p, q = _prime(rng, bits // 2), _prime(rng, bits // 2)
    return p * q, pow(65537, -1, (p - 1) * (q - 1))

def enc(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def _int(i):
    return enc(i.to_bytes((i.bit_length() + 7) // 8, "big"))

REALM, FORGER, WEAK = _rsa(1), _rsa(2), _rsa(3, 1024)

def jwk(key, kid="k1", **more):
    return dict({"kty": "RSA", "kid": kid, "use": "sig", "alg": "RS256", "n": _int(key[0]), "e": "AQAB"}, **more)

PINS = {identity.thumbprint(jwk(REALM))}
KEYS = identity.load_jwks({"keys": [jwk(REALM)]}, PINS)

def rs256(msg, key):
    n, d = key
    size = (n.bit_length() + 7) // 8
    tail = identity._SHA256 + hashlib.sha256(msg.encode()).digest()
    em = b"\x00\x01" + b"\xff" * (size - len(tail) - 3) + b"\x00" + tail
    return enc(pow(int.from_bytes(em, "big"), d, n).to_bytes(size, "big"))

def token(role="Owner", key=REALM, head=None, drop=(), **claims):
    c = dict({"iss": ISS, "aud": AUD, "sub": "u", "typ": "Bearer", "exp": NOW + 60,
              "realm_access": {"roles": [role]}, "aurora_desktops": ["plant"]}, **claims)
    c = {k: v for k, v in c.items() if k not in drop}
    msg = enc(json.dumps(head or {"alg": "RS256", "kid": "k1"}).encode()) + "." + enc(json.dumps(c).encode())
    return msg + "." + rs256(msg, key)

def hs256_with_public_key(secret):
    """The key confusion attack: HMAC keyed with what everyone can read."""
    msg = enc(b'{"alg":"HS256","kid":"k1"}') + "." + token().split(".")[1]
    return msg + "." + enc(hmac.new(secret, msg.encode(), hashlib.sha256).digest())

def verify(t):
    return identity.authenticate(t, KEYS, ISS, AUD, NOW)

N_BYTES = REALM[0].to_bytes(256, "big")
BAD = {
    "wrong key": token(key=FORGER),
    "wrong key sent inside the header": token(key=FORGER, head={"alg": "RS256", "kid": "k1", "jwk": jwk(FORGER)}),
    "unknown kid": token(head={"alg": "RS256", "kid": "k2"}),
    "alg none": enc(b'{"alg":"none","kid":"k1"}') + "." + token().split(".")[1] + ".",
    "HS256 with the modulus": hs256_with_public_key(N_BYTES),
    "HS256 with the JWK text": hs256_with_public_key(json.dumps(jwk(REALM)).encode()),
    "RS256 signature under another alg name": token(head={"alg": "RS512", "kid": "k1"}),
    "unknown crit header": token(head={"alg": "RS256", "kid": "k1", "crit": ["x"]}),
    "claims swapped": ".".join([token("Viewer").split(".")[0], token().split(".")[1], token("Viewer").split(".")[2]]),
    "junk in the signature": token() + "!!!!",
    "nested header": enc(b"[" * 12000) + ".e30.e30",
    "too long": token(pad="x" * identity.MAX_TOKEN),
    "not a token": "abc",
    "expired": token(exp=NOW),
    "no expiry": token(drop=("exp",)),
    "endless expiry": token(exp=float("inf")),
    "not yet valid": token(nbf=NOW + 1),
    "other audience": token(aud="other-app"),
    "other issuer": token(iss="https://elsewhere"),
    "ID token": token(typ="ID"),
    "missing role": token(realm_access={"roles": ["offline_access"]}),
    "no role claim": token(drop=("realm_access",)),
    "two roles": token(realm_access={"roles": ["Viewer", "Owner"]}),
    "desktops as one string": token("Member", aurora_desktops="plant"),
    "unknown clearance": token(aurora_clearance="secret"),
    "agent without an owner": token(aurora_kind="agent"),
    "guest after the end date": token("Guest", aurora_guest_until=NOW),
    "empty subject": token(sub=""),
}

class Spy:
    calls = 0
    def call(self, *a, **k):
        self.calls += 1

@pytest.mark.parametrize("why", sorted(BAD))
def test_refused_before_any_adapter_call(why):
    spy = Spy()
    with pytest.raises(perm.Refused, match="token not accepted"):
        identity.signed_call(spy, BAD[why], verify, "list_projects", "plant")
    assert spy.calls == 0

@pytest.mark.parametrize("tok", [None, ""])
def test_no_token_is_not_signed_in(tok):
    spy = Spy()
    with pytest.raises(perm.Refused, match="not signed in"):
        identity.signed_call(spy, tok, verify, "list_projects", "plant")
    assert spy.calls == 0

def test_a_good_token_becomes_the_principal_it_names():
    p = verify(token("Member", aud=["account", AUD], aurora_admin_of=["hr"], nbf=NOW,
                     realm_access={"roles": ["offline_access", "Member"]}))
    assert p == perm.Principal("u", "Member", desktops=frozenset({"plant"}), admin_of=frozenset({"hr"}))
    assert verify(token("Guest", aurora_guest_until=NOW + 1)).role == "Guest"

def test_only_pinned_signing_keys_are_loaded():
    both = {"keys": [jwk(FORGER, "evil"), jwk(REALM), jwk(REALM, "enc", use="enc", alg="RSA-OAEP")]}
    assert list(identity.load_jwks(both, PINS)) == ["k1"]
    for keys, pins in (([jwk(FORGER)], PINS), ([jwk(REALM)], set()),
                       ([jwk(REALM, use="enc")], PINS), ([jwk(REALM, alg="HS256")], PINS),
                       ([jwk(WEAK)], {identity.thumbprint(jwk(WEAK))}),
                       ([jwk(REALM), jwk(REALM)], PINS)):
        with pytest.raises(ValueError):
            identity.load_jwks({"keys": keys}, pins)

def test_thumbprint_matches_the_rfc_7638_example():
    n = ("0vx7agoebGcQSuuPiLJXZptN9nndrQmbXEps2aiAFbWhM78LhWx4cbbfAAtVT86zwu1RK7aPFFxuhDR1L6tSoc_BJECPebWKRXjBZCiFV4n3oknjhMs"
         "tn64tZ_2W-5JsGY4Hc5n9yBXArwl93lqt7_RN5w6Cf0h4QyQ5v-65YGjQR0_FDW2QvzqY368QQMicAtaSqzs8KJZgnYb9c7d0zgdAZHzu6qMQvRL5h"
         "ajrn1n91CbOpbISD08qNLyrdkt-bFTWhAI4vMQFh6WeZu0fM4lFd2NcRwr3XPksINHaQ-G_xBniIqbw0Ls1jF44-csFCur-kEgU8awapJzKnqDKgw")
    assert identity.thumbprint({"kty": "RSA", "n": n, "e": "AQAB"}) == "NzbLsXh8uDCcd-6MNwXF4W_7noWXFZAfHkxZsRGC9Xs"

@pytest.fixture
def cloudd(tmp_path, g, ledger):
    server, transport = mock_cloudd.start()
    yield server, transport, AgentVerse(transport, g, ledger, lambda name: str(tmp_path))
    server.shutdown()
    server.server_close()

def call(adapter, tok, op, **args):
    return identity.signed_call(adapter, tok, verify, op, "plant", args)

def test_the_mock_has_no_sign_in_of_its_own(cloudd):
    server, transport, _ = cloudd
    assert transport({"method": "GET", "path": "/api/projects", "body": None}) == {"route": True}
    assert server.seen == [("GET", "/api/projects")]

@pytest.mark.parametrize("why", ["wrong key", "alg none", "HS256 with the modulus", "expired", "missing role"])
def test_refused_token_never_reaches_cloudd(cloudd, why):
    server, _, av = cloudd
    with pytest.raises(perm.Refused):
        call(av, BAD[why], "list_projects")
    assert server.seen == []

def test_a_viewer_cannot_write_or_delete(cloudd):
    server, _, av = cloudd
    with pytest.raises(perm.Refused):
        call(av, token("Viewer"), "write_file", name="p", path="a.txt", content="x")
    with pytest.raises(perm.Refused):
        call(av, token("Viewer"), "delete_project", name="p")
    assert server.seen == []

def test_approval_needs_a_verified_person(cloudd, g):
    server, _, av = cloudd
    from aurora_contracts.gate import Held
    with pytest.raises(Held) as held:
        call(av, token(), "delete_project", name="p")
    for bad in (None, BAD["wrong key"], BAD["expired"], token(aurora_kind="agent", aurora_owner="u")):
        with pytest.raises(perm.Refused):
            identity.signed_approve(g, bad, verify, held.value.item["id"])
    assert server.seen == []
    assert identity.signed_approve(g, token(), verify, held.value.item["id"])

def test_owner_read_reaches_a_pinned_route(cloudd):
    server, _, av = cloudd
    assert call(av, token(), "list_projects") == {"route": True}
    assert server.seen == [("GET", "/api/projects")]

def test_every_adapter_path_is_a_pinned_route(cloudd):
    server, transport, av = cloudd
    args = {"name": "p", "session": "s", "capability": "c", "path": "f", "content": "x", "request_id": "r", "behavior": "deny"}
    for op in av.ops:
        req = av.build(op, {k: args[k] for k in op.params})
        assert transport(dict(req, body=None)) == {"route": True}, op.name    # paths only here

def test_area_grants_come_only_from_the_token():
    assert verify(token("Member", aurora_grants=["Personnel: confidential"])).grants == {"Personnel: confidential"}
    with pytest.raises(perm.Refused):
        verify(token("Member", aurora_grants="Personnel: confidential"))
