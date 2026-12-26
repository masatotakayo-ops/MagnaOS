"""The slice as a service, signed in by the real Keycloak. No file of the slice changes.
Real Buzz when AURORA_BUZZ_URL is set.
Still mocks: worker, model text, mail, tool hands, network policy, jail."""
import json, os, sys, urllib.error, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_slice import buzz_relay, core, mocks, server, verify
import keycloak

class Realm:
    issuer, audience = keycloak.ISSUER, keycloak.AUDIENCE

    def __init__(self):
        self.jwks = keycloak.keys()[0]

def real_buzz():
    """Put the real relay where the slice keeps its mock, and make the story's group there."""
    url, secret = os.environ["AURORA_BUZZ_URL"], os.environ["AURORA_BUZZ_SECRET"]
    story = core.load_story()
    relay = buzz_relay.RelayBuzz(url, secret)
    # "checker" reads the group back after a send; a private stream shows nothing to a non-member
    relay.provision(core.channel_of(story["group"]), story["person"]["id"],
                    os.environ.get("AURORA_BUZZ_AGENTS", "yield-analyst,checker").split(","), story["group"])
    mocks.MockBuzz = lambda: buzz_relay.RelayBuzz(url, secret)
    mocks.MOCKED = tuple(m for m in mocks.MOCKED if not m.startswith("Buzz"))

def main():
    server.MockRealm = Realm
    if os.environ.get("AURORA_BUZZ_URL"):
        real_buzz()
    # the signed record must not call Keycloak a mock here
    mocks.MOCKED = tuple(m for m in mocks.MOCKED if not m.startswith("Keycloak"))
    server.make(8765, core.load_story(), "/data/ledger").serve_forever()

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
