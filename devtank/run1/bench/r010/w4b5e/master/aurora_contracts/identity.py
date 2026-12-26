"""Front door: a Keycloak RS256 token becomes a Principal, or the call stops here.

The key set is pinned: load_jwks keeps only keys whose RFC 7638 thumbprint AURORA was given, and
nothing in a token (kid, jwk, jku, x5u) can add one. Claim names iss, aud, exp, nbf, sub, typ, and
realm_access.roles, and the certs endpoint /realms/{realm}/protocol/openid-connect/certs, come from
Keycloak documentation (not run here). The aurora_* claims are ones AURORA must map into the token.
Standard library only."""
import base64, hashlib, hmac, json, math, re
from . import permissions as perm

_SHA256 = bytes.fromhex("3031300d060960864801650304020105000420")   # DigestInfo, PKCS#1 v1.5
_B64 = re.compile(r"[A-Za-z0-9_-]*")
MAX_TOKEN = 16384

def _b64(s):
    if not _B64.fullmatch(s):           # the decoder would silently drop other characters
        raise ValueError("not base64url")
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

def thumbprint(jwk):
    """RFC 7638 SHA-256 thumbprint of an RSA key."""
    text = json.dumps({k: jwk[k] for k in ("e", "kty", "n")}, sort_keys=True, separators=(",", ":"))
    return base64.urlsafe_b64encode(hashlib.sha256(text.encode()).digest()).rstrip(b"=").decode()

def load_jwks(jwks, pins):
    """A realm's key list -> {kid: (n, e)}, pinned signing keys only. Raise ValueError if unusable."""
    keys = {}
    for k in jwks["keys"]:
        # Keycloak also publishes an encryption key (RSA-OAEP): it never signs anything.
        if k.get("kty") != "RSA" or k.get("use", "sig") != "sig" or k.get("alg", "RS256") != "RS256":
            continue
        if thumbprint(k) not in pins:
            continue
        n, e = int.from_bytes(_b64(k["n"]), "big"), int.from_bytes(_b64(k["e"]), "big")
        if n.bit_length() < 2048 or e != 65537 or k["kid"] in keys:
            raise ValueError("pinned key is weak or its kid is repeated")
        keys[k["kid"]] = (n, e)
    if not keys:
        raise ValueError("no pinned signing key in the key list")
    return keys

def _verified_claims(token, keys):
    head, body, sig = token.split(".")
    h = json.loads(_b64(head))
    # The algorithm is fixed here, never chosen by the token: this stops none and HS256.
    if h["alg"] != "RS256" or "crit" in h:
        raise ValueError("algorithm")
    n, e = keys[h["kid"]]
    size = (n.bit_length() + 7) // 8
    raw = _b64(sig)
    s = int.from_bytes(raw, "big")
    if len(raw) != size or s >= n:
        raise ValueError("signature size")
    tail = _SHA256 + hashlib.sha256((head + "." + body).encode("ascii")).digest()
    want = b"\x00\x01" + b"\xff" * (size - len(tail) - 3) + b"\x00" + tail
    if not hmac.compare_digest(pow(s, e, n).to_bytes(size, "big"), want):
        raise ValueError("signature")
    return json.loads(_b64(body))

def _time(v):
    if type(v) not in (int, float) or not math.isfinite(v):
        raise ValueError("not a time")
    return v

def _names(v):
    # A single-valued mapper sends a string; frozenset("plant") would be five desktops.
    if not isinstance(v, list) or not all(isinstance(x, str) and x for x in v):
        raise ValueError("not a list of names")
    return frozenset(v)

def authenticate(token, keys, issuer, audience, now):
    """keys comes from load_jwks. Anything not proven is Refused."""
    if not token:
        raise perm.Refused("not signed in")
    try:
        if len(token) > MAX_TOKEN:
            raise ValueError("too long")
        c = _verified_claims(token, keys)
        aud = c["aud"] if isinstance(c["aud"], list) else [c["aud"]]
        if c["iss"] != issuer or audience not in aud:
            raise ValueError("issuer or audience")
        if c["typ"] != "Bearer":                    # an ID token is not an access token
            raise ValueError("token type")
        if not now < _time(c["exp"]) or ("nbf" in c and now < _time(c["nbf"])):
            raise ValueError("expired or early")
        roles = [r for r in c["realm_access"]["roles"] if r in perm.ROLES]
        kind, owner = c.get("aurora_kind", "person"), c.get("aurora_owner", "")
        clearance = c.get("aurora_clearance", "internal")
        if len(roles) != 1 or kind not in ("person", "agent") or clearance not in perm.CLASSES:
            raise ValueError("role, kind, or clearance")
        if not isinstance(c["sub"], str) or not c["sub"] or not isinstance(owner, str) or (kind == "agent" and not owner):
            raise ValueError("subject or owner")
        until = _time(c.get("aurora_guest_until", 0))
        # Checked here because adapters do not pass the clock to permissions.check.
        if roles[0] == "Guest" and not now < until:
            raise ValueError("guest access ended")
        return perm.Principal(c["sub"], roles[0], kind=kind, owner=owner, clearance=clearance,
                              desktops=_names(c.get("aurora_desktops", [])),
                              admin_of=_names(c.get("aurora_admin_of", [])), expires=float(until),
                              grants=_names(c.get("aurora_grants", [])))
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError, RecursionError):
        raise perm.Refused("token not accepted")

# The two ways a person or agent reaches an effect: an adapter call, and an approval of a held one.
# verify is authenticate with keys, issuer, audience, and clock bound by the server.
def signed_call(adapter, token, verify, op, desktop, args=None, **checks):
    return adapter.call(verify(token), op, desktop, args, **checks)

def signed_approve(gate, token, verify, item_id):
    return gate.approve(item_id, verify(token))
