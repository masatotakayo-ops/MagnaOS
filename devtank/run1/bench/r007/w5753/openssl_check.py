"""An independent RS256 signer (openssl) against front.verify_token."""
import base64, json, subprocess, sys, tempfile, os
sys.path.insert(0, sys.argv[1])
from aurora_contracts.front import verify_token
from aurora_contracts import permissions as perm
d = tempfile.mkdtemp(); key = os.path.join(d, "k.pem")
subprocess.run(["openssl", "genrsa", "-out", key, "2048"], check=True, capture_output=True)
n = int(subprocess.check_output(["openssl", "rsa", "-in", key, "-noout", "-modulus"], text=True).split("=")[1], 16)
enc = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
msg = enc(b'{"alg":"RS256","kid":"o"}') + "." + enc(json.dumps({"iss": "i", "aud": "a", "sub": "s", "exp": 2, "realm_access": {"roles": ["Owner"]}}).encode())
sig = subprocess.run(["openssl", "dgst", "-sha256", "-sign", key], input=msg.encode(), check=True, capture_output=True).stdout
print("openssl-signed 2048-bit token accepted as", verify_token(msg + "." + enc(sig), {"o": (n, 65537)}, "i", "a", 1).role)
try:
    verify_token(msg + "." + enc(bytes([sig[0] ^ 1]) + sig[1:]), {"o": (n, 65537)}, "i", "a", 1)
    print("FAIL")
except perm.Refused:
    print("same token, one signature bit flipped: refused")
