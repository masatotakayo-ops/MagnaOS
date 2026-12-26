"""The slice as a service, signed in by the real Keycloak. No file of the slice changes.
Still mocks: worker, model text, Buzz (in memory), mail, tool hands, network policy, jail."""
import json, sys, threading, urllib.error, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_slice import core, mocks, server, verify
from aurora_contracts import permissions as perm
import keycloak

class Realm:
    issuer, audience = keycloak.ISSUER, keycloak.AUDIENCE

    def __init__(self):
        self.jwks = keycloak.keys()[0]

# One engine per desktop: its own door (port), Ledger, Decide, gate, and budget. A job id or a Decide
# id means something only together with its desktop.
DESKTOPS = (("plant", 8765, None, "/data/ledger"),
            ("finance", 8766, "/app/deploy/staging/finance/story.json", "/data/ledger-finance"))

def _one_holder_missing(*_):
    raise perm.Refused("a workspace setting cannot change through one desktop's door on staging")

def engine(desktop, port, story, folder):
    s = server.make(port, core.load_story(story), folder)
    if s.app.story["desktop"] != desktop:
        raise SystemExit("door %s holds the story of %s" % (desktop, s.app.story["desktop"]))
    # Fail closed: air gap and the worker rule are workspace wide, and each engine would hold its own copy.
    s.app._setting = s.app.set_worker_requests = _one_holder_missing
    return s

def main():
    server.MockRealm = Realm
    # the signed record must not call Keycloak a mock here
    mocks.MOCKED = tuple(m for m in mocks.MOCKED if not m.startswith("Keycloak"))
    doors = [engine(*d) for d in DESKTOPS]
    for s in doors[1:]:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    doors[0].serve_forever()

def health():
    """Healthy: every door answers and refuses an unsigned caller, and every signed Ledger verifies."""
    for _, port, _, folder in DESKTOPS:
        try:
            urllib.request.urlopen("http://127.0.0.1:%d/state" % port, timeout=4)
            return 1
        except urllib.error.HTTPError as e:
            if e.code != 401:
                return 1
        except OSError:
            return 1
        if verify.main([folder]):
            return 1
    return 0

if __name__ == "__main__":
    sys.exit(health() if sys.argv[1:] == ["health"] else main())
