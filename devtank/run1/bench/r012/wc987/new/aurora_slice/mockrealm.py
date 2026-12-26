"""MOCK identity provider. Stands in for Keycloak (not run here). The key comes from a fixed seed, so
anyone with this file can sign a token: it protects nothing and never ships. The server is only given
verify(); the checks behind it are the real aurora_contracts.identity ones."""
import base64, hashlib, json, random, time

from aurora_contracts import identity

ISSUER, AUDIENCE = "https://id.mock.invalid/realms/slice", "aurora"
_SMALL = [p for p in range(3, 2000, 2) if all(p % q for q in range(3, int(p ** .5) + 1, 2))]


def _prime(rng, bits):
    while True:
        p = rng.getrandbits(bits) | (3 << (bits - 2)) | 1
        if p % 65537 != 1 and all(p % q for q in _SMALL) and all(pow(a, p - 1, p) == 1 for a in (2, 3, 5)):
            return p


def keypair(seed):
    rng = random.Random(seed)
    p, q = _prime(rng, 1024), _prime(rng, 1024)
    return p * q, pow(65537, -1, (p - 1) * (q - 1))


def _enc(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


KEY = keypair("aurora-slice-mock")
_JWK = {"kty": "RSA", "kid": "mock", "use": "sig", "alg": "RS256", "e": "AQAB",
        "n": _enc(KEY[0].to_bytes(256, "big"))}
KEYS = identity.load_jwks({"keys": [_JWK]}, {identity.thumbprint(_JWK)})


def token(sub, role, desktops=("plant",), key=KEY, ttl=3600, **claims):
    c = dict({"iss": ISSUER, "aud": AUDIENCE, "sub": sub, "typ": "Bearer", "exp": time.time() + ttl,
              "realm_access": {"roles": [role]}, "aurora_desktops": list(desktops)}, **claims)
    msg = _enc(b'{"alg":"RS256","kid":"mock"}') + "." + _enc(json.dumps(c).encode())
    n, d = key
    tail = identity._SHA256 + hashlib.sha256(msg.encode()).digest()
    em = b"\x00\x01" + b"\xff" * (256 - len(tail) - 3) + b"\x00" + tail
    return msg + "." + _enc(pow(int.from_bytes(em, "big"), d, n).to_bytes(256, "big"))


def verify(t):
    return identity.authenticate(t, KEYS, ISSUER, AUDIENCE, time.time())
