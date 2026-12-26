"""The real Keycloak realm in the shape the slice expects. identity.py (G2) checks every token."""
import json, time, urllib.request
from aurora_contracts import identity

ISSUER, AUDIENCE = "http://keycloak:8080/realms/aurora", "aurora"

def keys():
    """Key list and pins. STAGING ONLY: pins are taken at start (trust on first use). The server
    build reads them from a file the owner wrote."""
    with urllib.request.urlopen(ISSUER + "/protocol/openid-connect/certs", timeout=10) as r:
        jwks = json.load(r)
    return jwks, identity.load_jwks(jwks, {identity.thumbprint(k) for k in jwks["keys"] if k.get("use") == "sig"})
