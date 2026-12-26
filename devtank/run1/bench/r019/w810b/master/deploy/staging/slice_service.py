"""The slice as a service: one engine and one signed Ledger per desktop, signed in by the real
Keycloak, posting to the real Buzz relay. A token opens the desktops it names and its own personal
one; the list comes from the realm (aurora_slice/desktops.py).
Still stand-ins: worker, draft text, mail, tool hands, network policy, jail (deploy/STANDINS.md)."""
import json, os, sys, threading, time, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_contracts import identity, permissions as perm
from aurora_contracts.job import BadMove
from aurora_slice import desktops, meeting, mocks, model, server, verify
import keycloak

DATA = os.environ.get("AURORA_DATA", "/data")
HOSTS = ("127.0.0.1", "localhost", "slice")
LIVE = os.environ.get("AURORA_BUZZ") != "stand-in"

def main():
    mocks.MOCKED = tuple(m for m in mocks.MOCKED
                         if not m.startswith("Keycloak") and not (LIVE and m.startswith("Buzz")))
    if LIVE:
        from aurora_slice import buzz_live

    def build(story, folder):
        if LIVE:
            mocks.MockBuzz = lambda: buzz_live.LiveBuzz(namespace=story["desktop"])
        return desktops.core.Slice(story, folder)

    desks = desktops.Desktops(DATA, build, desktops.make_group if LIVE else None,
                              os.environ.get("AURORA_ADMIN", "ada"))
    keys = keycloak.keys()[1]

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, kind="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _json(self, code, value):
            self._send(code, json.dumps(value).encode())

        def _who(self, asked=None):
            """(Principal on that desktop, desktop, engine, lock), or None after answering 401 or 403."""
            p = self._signed()
            if p is None:
                return None
            try:
                return desks.open(p, asked)
            except perm.Refused as e:
                return self._json(403, {"error": str(e)})

        def _signed(self):
            if self.headers.get("Host", "").split(":")[0] not in HOSTS:
                return self._json(403, {"error": "not this host"})
            scheme, _, tok = self.headers.get("Authorization", "").partition(" ")
            try:
                return identity.authenticate(tok if scheme == "Bearer" else "", keys,
                                             keycloak.ISSUER, keycloak.AUDIENCE, time.time())
            except perm.Refused as e:
                return self._json(401, {"error": str(e)})

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path == "/desktops":
                p = self._signed()
                if p is not None:
                    self._json(200, {"desktops": desktops.listed(p) if p.kind == "person" else []})
                return
            who = self._who(q.get("desktop", [None])[0])
            if who is None:
                return
            app = who[2]
            if u.path == "/":
                return self._send(200, server.page(os.path.join(server.HERE, "mockup.html")), "text/html")
            if u.path != "/state":
                return self._json(404, {"error": "no such path"})
            with who[3]:
                job = next(reversed(app.jobs.values()), None)
                after = int(q.get("after", ["-1"])[0])
                self._json(200, {
                    "desktop": who[1], "job": job and {"id": job.id, "state": job.state, "evidence": job.evidence},
                    "jobs": {j.id: j.state for j in app.jobs.values()},
                    "text": app.plan[job.id]["text"] if job else "", "open": list(app.board.decide),
                    "decide": app.board.decide,
                    "refuse_only": [i for i in app.board.decide if not app.approvable(i)],
                    "sent": len(app.buzz_mock.log), "chain_ok": app.ledger.check(),
                    "budget": {"spent": sum(j.spent_money for j in app.jobs.values()),
                               "limit": app.caps.get(who[1], app.story.get("desktop_budget", app.story.get("budget")))},
                    "warnings": [dict(e["data"], seq=e["seq"]) for e in app.ledger.events
                                 if e["type"] == "budget.warn" and e["desktop"] == who[1]],
                    "entries": len(app.ledger.events),
                    "events": [e for e in app.ledger.feed()
                               if e["seq"] > after and e["desktop"] in (who[1], "workspace")]})

        def do_POST(self):
            if self.headers.get("Content-Type") != "application/json":
                return self._json(403, {"error": "JSON only"})
            try:
                a = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
                asked = a.get("desktop")
                if asked is not None and not isinstance(asked, str):
                    raise ValueError("desktop")
            except (ValueError, AttributeError):
                return self._json(400, {"error": "not a JSON object"})
            who = self._who(asked)
            if who is None:
                return
            p, desktop, app, lock = who
            reply = {}
            try:
                if self.path == "/meeting/token":
                    key, _, secret = os.environ["LIVEKIT_KEYS"].partition(":")
                    reply = {"token": meeting.agent_token(key.strip(), secret.strip(), app.agent_for(p),
                                                          desktop, a["room"])}
                elif self.path == "/model/ask":
                    reply = {"said": model.Model().generate(p, desktop, str(a["text"]))}
                else:
                    with lock:
                        if self.path == "/say":
                            reply = {"said": app.say(a["text"], p, desktop)}
                        elif self.path == "/decide":
                            {"approve": app.approve, "deny": app.deny}[a["decision"]](a["id"], p)
                        elif self.path == "/budget":
                            reply = {"held": app.set_budget(desktop, a["amount"], p)}
                        else:
                            return self._json(404, {"error": "no such path"})
            except (perm.Refused, BadMove, KeyError, TypeError, ValueError) as e:
                return self._json(409, {"error": str(e)})
            except (OSError, ConnectionError) as e:
                return self._json(503, {"error": str(e)})
            self._json(200, reply)

    ThreadingHTTPServer(("0.0.0.0", 8765), H).serve_forever()

def health():
    """Healthy: the door answers, refuses an unsigned caller, and every signed Ledger still verifies."""
    try:
        urllib.request.urlopen("http://127.0.0.1:8765/state", timeout=4)
        return 1
    except urllib.error.HTTPError as e:
        if e.code != 401:
            return 1
    return max((verify.main([os.path.join(DATA, d)]) for d in os.listdir(DATA)
                if os.path.isfile(os.path.join(DATA, d, "story.json"))), default=0)

if __name__ == "__main__":
    sys.exit(health() if sys.argv[1:] == ["health"] else main())
