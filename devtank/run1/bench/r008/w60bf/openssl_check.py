"""python3 -B openssl_check.py : a key and signature made by openssl, read through load_jwks."""
import base64, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/master")
from aurora_contracts import identity, permissions as perm
def enc(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def run(*a, data=None): return subprocess.run(["openssl", *a], input=data, capture_output=True, check=True).stdout
with tempfile.TemporaryDirectory() as d:
    key = d + "/k.pem"
    run("genrsa", "-out", key, "2048")
    n = bytes.fromhex(run("rsa", "-in", key, "-noout", "-modulus").decode().split("=")[1].strip())
    jwk = {"kty": "RSA", "kid": "k1", "use": "sig", "n": enc(n), "e": "AQAB"}
    keys = identity.load_jwks({"keys": [jwk]}, {identity.thumbprint(jwk)})
    claims = {"iss": "i", "aud": "aurora", "sub": "u", "typ": "Bearer", "exp": 2000, "realm_access": {"roles": ["Owner"]}}
    msg = enc(b'{"alg":"RS256","kid":"k1"}') + "." + enc(json.dumps(claims).encode())
    tok = msg + "." + enc(run("dgst", "-sha256", "-sign", key, data=msg.encode()))
    print("openssl-signed token:", identity.authenticate(tok, keys, "i", "aurora", 1000).role)
    pem = run("rsa", "-in", key, "-pubout")
    head = enc(b'{"alg":"HS256","kid":"k1"}') + "." + msg.split(".")[1]
    mac = run("dgst", "-sha256", "-mac", "HMAC", "-macopt", "hexkey:" + pem.hex(), "-binary", data=head.encode())
    try:
        identity.authenticate(head + "." + enc(mac), keys, "i", "aurora", 1000); print("HS256 with public PEM: ACCEPTED")
    except perm.Refused as e:
        print("HS256 with public PEM: refused,", e)
