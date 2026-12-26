"""Sign in at the real Keycloak and call a slice door. raw: the body is not JSON."""
import json, os, urllib.error, urllib.parse, urllib.request
import keycloak

def token(user):
    form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora",
                                   "username": user, "password": os.environ["PW"]}).encode()
    with urllib.request.urlopen(keycloak.ISSUER + "/protocol/openid-connect/token", form, timeout=10) as r:
        return json.load(r)["access_token"]

def call(url, tok, body=None, raw=False):
    req = urllib.request.Request(url, body and json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    read = (lambda r: r.read().decode()) if raw else json.load
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, read(r)
    except urllib.error.HTTPError as e:
        return e.code, read(e)
