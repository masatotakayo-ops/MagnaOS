"""The slice as a service, signed in by the real Keycloak. No file of the slice changes.
Still mocks: worker, model text, Buzz (in memory), mail, tool hands, network policy, jail."""
import json, os, sys, urllib.error, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_slice import core, mocks, server, verify
import keycloak

class Realm:
    issuer, audience = keycloak.ISSUER, keycloak.AUDIENCE

    def __init__(self):
        self.jwks = keycloak.keys()[0]

def main():
    server.MockRealm = Realm
    # the signed record must not call Keycloak a mock here
    mocks.MOCKED = tuple(m for m in mocks.MOCKED if not m.startswith("Keycloak"))
    server.make(8765, core.load_story(os.environ.get("AURORA_STORY") or None), "/data/ledger").serve_forever()

def health():
    """Healthy: the door answers, refuses an unsigned caller, and the signed Ledger still verifies."""
    try:
        urllib.request.urlopen("http://127.0.0.1:8765/state", timeout=4)
        return 1
    except urllib.error.HTTPError as e:
        if e.code != 401:
            return 1
    return verify.main(["/data/ledger"])

if __name__ == "__main__":
    sys.exit(health() if sys.argv[1:] == ["health"] else main())
