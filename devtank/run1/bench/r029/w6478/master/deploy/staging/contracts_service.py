"""aurora_contracts as a service: GET /whoami turns a Keycloak token into the Principal, or says 401."""
import json, sys, time, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_contracts import identity, permissions as perm
import keycloak

def main():
    _, keys = keycloak.keys()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            scheme, _, token = self.headers.get("Authorization", "").partition(" ")
            try:
                p = identity.authenticate(token if scheme == "Bearer" else "", keys,
                                          keycloak.ISSUER, keycloak.AUDIENCE, time.time())
                code, out = 200, {"id": p.id, "role": p.role, "desktops": sorted(p.desktops)}
            except perm.Refused as e:
                code, out = 401, {"error": str(e)}
            body = json.dumps(out).encode()
            self.send_response(code)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    ThreadingHTTPServer(("0.0.0.0", 8700), H).serve_forever()

if __name__ == "__main__":
    if sys.argv[1:] == ["health"]:
        try:
            urllib.request.urlopen("http://127.0.0.1:8700/whoami", timeout=4)
        except urllib.error.HTTPError as e:
            sys.exit(0 if e.code == 401 else 1)
        sys.exit(1)                      # answered an unsigned caller: unhealthy
    main()
