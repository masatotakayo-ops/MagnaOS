"""Run in the slice container of the UNCHANGED staging stack. Expected (written before running):
pete cannot read or ask anything (the server serves one desktop, plant) and a second job while one is open is refused."""
import json, os, sys, urllib.error, urllib.parse, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
import keycloak

def token(user):
    form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora", "username": user, "password": os.environ["PW"]}).encode()
    return json.load(urllib.request.urlopen(keycloak.ISSUER + "/protocol/openid-connect/token", form, timeout=10))["access_token"]

def call(user, path, body=None):
    req = urllib.request.Request("http://127.0.0.1:8765" + path, body and json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + token(user), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)

ASK = "Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads"
print("lena asks      ", call("lena", "/say", {"text": ASK})[0])
print("lena asks again", call("lena", "/say", {"text": ASK}))
print("pete state     ", call("pete", "/state"))
print("pete asks      ", call("pete", "/say", {"text": "Chase the delayed shipment in q4_invoice.json with PaperWorks and tell Finance leads"}))
