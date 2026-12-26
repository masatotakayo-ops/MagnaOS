"""The front of AgentVerse cloudd, which has no authorization of its own (E0005).

Token -> Principal -> adapter -> gate -> HTTP. Keycloak access tokens are RS256 JWTs; the claim
names realm_access.roles, iss, aud, exp, sub come from Keycloak documentation (not run here).
The aurora_* claims are ones AURORA must map into the token. Standard library only.
"""
import base64, hashlib, hmac, http.client, json
from urllib.parse import urlsplit
from . import permissions as perm

_SHA256 = bytes.fromhex("3031300d060960864801650304020105000420")

def _b64(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

def verify_token(token, keys, issuer, audience, now):
    """keys: {kid: (n, e)} from the realm's key list. Anything not proven is Refused."""
    try:
        head, body, sig = token.split(".")
        h = json.loads(_b64(head))
        if h["alg"] != "RS256":
            raise ValueError
        n, e = keys[h["kid"]]
        size = (n.bit_length() + 7) // 8
        raw = _b64(sig)
        s = int.from_bytes(raw, "big")
        if len(raw) != size or s >= n:
            raise ValueError
        tail = _SHA256 + hashlib.sha256((head + "." + body).encode()).digest()
        want = b"\x00\x01" + b"\xff" * (size - len(tail) - 3) + b"\x00" + tail
        if not hmac.compare_digest(pow(s, e, n).to_bytes(size, "big"), want):
            raise ValueError
        c = json.loads(_b64(body))
        aud = c["aud"] if isinstance(c["aud"], list) else [c["aud"]]
        if c["iss"] != issuer or audience not in aud or not now < c["exp"] or not c["sub"]:
            raise ValueError
        roles = [r for r in c["realm_access"]["roles"] if r in perm.ROLES]
        if len(roles) != 1 or c.get("aurora_kind", "person") not in ("person", "agent"):
            raise ValueError
        return perm.Principal(
            c["sub"], roles[0], kind=c.get("aurora_kind", "person"), owner=c.get("aurora_owner", ""),
            desktops=frozenset(c.get("aurora_desktops", [])), clearance=c.get("aurora_clearance", "internal"),
            admin_of=frozenset(c.get("aurora_admin_of", [])), expires=float(c.get("aurora_guest_until", 0)),
            grants=frozenset(c.get("aurora_grants", [])))
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
        raise perm.Refused("token not accepted")

def front_call(adapter, token, verify, op, desktop, args=None, **kw):
    """The only way in: the Principal comes from a verified token, never from the caller."""
    return adapter.call(verify(token) if token else None, op, desktop, args, **kw)

def http_transport(base_url, timeout=10):
    """Send an adapter request to cloudd. bytes go out as they are; dicts go out as JSON."""
    u = urlsplit(base_url)
    def send(req):
        body, headers = req["body"], {}
        if isinstance(body, bytes):
            headers["Content-Type"] = "application/octet-stream"
        elif body is not None:
            body, headers["Content-Type"] = json.dumps(body).encode(), "application/json"
        conn = http.client.HTTPConnection(u.hostname, u.port, timeout=timeout)
        try:
            conn.request(req["method"], req["path"], body, headers)
            r = conn.getresponse()
            data = r.read()
            if not 200 <= r.status < 300:      # redirects are not followed
                raise perm.Refused("cloudd answered %d" % r.status)
            return r.status, data
        finally:
            conn.close()
    return send
