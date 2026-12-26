"""Front door: a token becomes a Principal, or the call stops here. HMAC stands in for Keycloak's
signed JWT (RS256); the real Keycloak check is not run here."""
import base64, hashlib, hmac, json
from . import permissions as perm

def _sig(body, key):
    return hmac.new(key, body.encode(), hashlib.sha256).hexdigest()

def issue(claims, key):
    body = base64.urlsafe_b64encode(json.dumps(claims, sort_keys=True).encode()).decode()
    return body + "." + _sig(body, key)

def authenticate(token, key, now):
    if not token or token.count(".") != 1:
        raise perm.Refused("not signed in")
    body, sig = token.split(".")
    if not hmac.compare_digest(sig.encode(), _sig(body, key).encode()):
        raise perm.Refused("forged token")
    c = json.loads(base64.urlsafe_b64decode(body))
    if now >= c["exp"]:
        raise perm.Refused("token expired")
    return perm.Principal(c["sub"], c["role"], desktops=frozenset(c.get("desktops", ())),
                          clearance=c.get("clearance", "internal"))
