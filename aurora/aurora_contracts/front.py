"""The front of AgentVerse cloudd, which has no authorization of its own (E0005).

Token -> Principal -> adapter -> gate -> HTTP. Keycloak access tokens are RS256 JWTs; the claim
names realm_access.roles, iss, aud, exp, sub come from Keycloak documentation (not run here).
The aurora_* claims are ones AURORA must map into the token. Standard library only.
"""
import http.client, json
from urllib.parse import urlsplit
from . import permissions as perm
from .identity import _SHA256, authenticate as verify_token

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
