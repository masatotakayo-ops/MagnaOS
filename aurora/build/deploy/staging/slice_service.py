"""The slice as a service: one engine and one signed Ledger per desktop, signed in by the real
Keycloak, posting to the real Buzz relay. Desktops come from the realm groups in the token, plus one
personal desktop per person (aurora_slice/desktops.py).
Still stand-ins: worker, draft text, mail, tool hands, network policy, jail (deploy/STANDINS.md)."""
import json, os, sys, threading, time, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_contracts import identity, permissions as perm
from aurora_contracts.job import BadMove
from aurora_slice import (admin, answer, board, brand, core, desktops, egress, first_run, meeting, mocks, model,
                          outage, places, server, settings_api, team, truth, verify, web, workspace)
import keycloak, keycloak_admin, keycloak_setup

DATA = os.environ.get("AURORA_DATA", "/data")
HOSTS = ("127.0.0.1", "localhost", "slice")
LIVE = os.environ.get("AURORA_BUZZ") != "stand-in"

EVERY = ("show every desktop", "status everywhere", "show status everywhere")

def load(desktop, story, folder, top):
    """One engine for one desktop. Desktops.get calls this under its own lock, one at a time."""
    top.admit(desktop)
    if LIVE:
        from aurora_slice import buzz_live
        mocks.MockBuzz = lambda: buzz_live.LiveBuzz(namespace=desktop)
    app = core.Slice(story, folder, holder=top.settings)
    app.roster = lambda: top.roster()          # who the wizard made, read when asked
    return app

def main():
    print("second person for access changes:", "on" if perm.second_person() else "off", flush=True)
    mocks.MOCKED = tuple(m for m in mocks.MOCKED
                         if not m.startswith("Keycloak") and not (LIVE and m.startswith("Buzz")))
    top = workspace.Workspace(DATA)
    # every connection this process makes, in every thread: read the one holder now, record in the top chain
    egress.guard(lambda: settings_api.stored(top.settings, settings_api.AIR),
                 lambda host: top.ledger.emit("admin.action", "aurora", "workspace",
                                              data={"cat": "airgap", "act": "refused outside call", "obj": host}))
    watch = outage.Watch({name: outage.http_probe(url) for name, url in {
        "buzz": os.environ.get("AURORA_BUZZ_HEALTH_URL", "http://buzz:8080/_readiness"),
        "livekit": os.environ.get("AURORA_LIVEKIT_URL", "http://livekit:7880") + "/",
        # the model service itself, never what is behind it: any answer, a 404 too, means it is there
        "model": os.environ.get("AURORA_MODEL_URL", "") + "/alive",
        "keycloak": keycloak.ISSUER + "/.well-known/openid-configuration"}.items()
        if LIVE or name != "buzz"}).start()
    model.chosen = lambda: settings_api.stored(top.settings, settings_api.MODEL)
    boards, asked_setup = desktops.Desktops(DATA, lambda d, s, f: load(d, s, f, top)), set()
    office = admin.Admin(top, keycloak_admin.KeycloakAdmin(os.environ.get("AURORA_SETUP_SECRET", "")), boards,
                         names=lambda: {r["sub"]: n for n, r in setup.roster().items()})   # setup is made below
    for d in boards.saved():          # a restart finds every desktop that ever held something
        try:
            top.anchor(d, boards.get(d)[0].ledger)
        except OSError as e:          # relay away or history broken: tried again on its next visit
            print("desktop", d, "not opened yet:", e, flush=True)

    def offer_group(app, lock, p, desktop):
        """The first time an admin of a desktop comes by, the group set-up is held in their name.
        Once per process: a no is asked again only after a restart."""
        if not LIVE or desktop in asked_setup:
            return
        try:
            perm.check(p, "access", desktop)
        except perm.Refused:
            return
        with lock:
            desktops.set_up_group(app, p)
            asked_setup.add(desktop)
        top.anchor(desktop, app.ledger)

    def everywhere(p):
        """One answer across the desktops this person may read, each asked under its own lock and
        refused or left out by the same rule as its own door. Each figure is anchored first."""
        seen = {}
        for d in sorted(list(boards.apps)):
            try:
                q, _key = desktops.resolve(p, d, known=tuple(boards.apps))
            except perm.Refused:
                continue
            app, lock = boards.get(d)
            with lock:
                top.anchor(d, app.ledger)
                seen[d] = {"jobs": {j.id: j.state for j in app.jobs.values()}, "open": len(app.board.decide),
                           "airgapped": bool(app.airgapped()), "worker_answer": app.answer_mode(),
                           "entries": len(app.ledger.events), "head": app.ledger.head()}
        return {"desktops": seen, "workspace_head": top.ledger.head()}

    keys = keycloak.keys()[1]

    setup = first_run.FirstRun(top, keycloak_setup.KeycloakSetup(os.environ.get("AURORA_SETUP_SECRET", "")),
                               os.environ.get("AURORA_SETUP_CODE", ""), settings_api.models)
    top.roster = setup.roster

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, kind="application/json", set_cookies=()):
            self.send_response(code)
            self.send_header("Content-Security-Policy", brand.CSP)
            self.send_header("X-Content-Type-Options", "nosniff")
            for c in set_cookies:
                self.send_header("Set-Cookie", c)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _json(self, code, value):
            self._send(code, json.dumps(value).encode())

        def _signed_in(self, tok):
            # one door: the wizard names the person, then the role change law judges the token
            return office.door(setup.person(identity.authenticate(tok, keys, keycloak.ISSUER, keycloak.AUDIENCE, time.time())), tok)

        def _setup(self):
            """The only door without a sign-in that writes: the setup code, and only while empty."""
            if self.headers.get("Host", "").split(":")[0] not in HOSTS:
                return self._json(403, {"error": "not this host"})
            try:
                if self.command == "POST":
                    if self.headers.get("Content-Type") != "application/json":
                        return self._json(403, {"error": "JSON only"})
                    a = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 65536)))
                    return self._json(200, setup.run(a))
                why = setup.closed()
                if why:
                    return self._json(409, {"error": "setup refused: " + why})
                if self.path == "/setup/options":
                    return self._json(200, {"models": settings_api.models()})
                with open(os.path.join(server.HERE, "first_run.js"), "rb") as f:
                    script = f.read()
                html = server.page(os.path.join(server.HERE, "mockup.html"), bridge=False)   # nobody is signed in: no live reads
                return self._send(200, first_run.wizard(html, script), "text/html")
            except (perm.Refused, ValueError) as e:
                return self._json(409, {"error": str(e)})
            except OSError as e:
                return self._json(503, {"error": str(e)})

        def _front_page(self):
            """A browser without a valid sign-in gets the sign-in page, which holds no data."""
            try:
                self._signed_in(web.bearer(self.headers))
            except perm.Refused:
                if self.headers.get("Host", "").split(":")[0] not in HOSTS:
                    self._json(403, {"error": "not this host"})
                    return True
                try:
                    empty = setup.closed() is None
                except OSError:
                    empty = False
                if empty:                                   # nobody can sign in yet
                    self.send_response(302)
                    self.send_header("Location", "/setup")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return True
                self._send(200, web.SIGNIN, "text/html")
                return True

        def _sign_in(self):
            """/signin: name and password to Keycloak. /signin/renew: a new token. /signout: forget."""
            if self.headers.get("Host", "").split(":")[0] not in HOSTS:
                return self._json(403, {"error": "not this host"})
            if self.headers.get("Content-Type") != "application/json":
                return self._json(403, {"error": "JSON only"})
            try:
                a = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 4096)))
                if self.path == "/signout":
                    return self._send(200, b"{}", set_cookies=web.cookies(None))
                if self.path == "/signin":
                    form = {"grant_type": "password", "username": str(a["username"]), "password": str(a["password"])}
                    no = "sign-in refused: the user name or password is wrong"
                else:
                    form = {"grant_type": "refresh_token", "refresh_token": web.cookie(self.headers, web.REFRESH)}
                    no = "sign-in refused: the sign-in has ended, sign in again"
            except (ValueError, KeyError, TypeError):
                return self._json(400, {"error": "not a sign-in"})
            try:
                got = web.grant(keycloak.ISSUER + "/protocol/openid-connect/token", form)
            except OSError as e:
                return self._json(503, {"error": "Keycloak cannot be reached: %s" % e})
            if got is None:
                return self._send(401, json.dumps({"error": no}).encode(), set_cookies=web.cookies(None))
            self._send(200, b"{}", set_cookies=web.cookies(got))

        def _who(self, asked=None):
            """(Principal, desktop), or None after answering 401 or 403."""
            if self.headers.get("Host", "").split(":")[0] not in HOSTS:
                return self._json(403, {"error": "not this host"})
            try:
                p = self._signed_in(web.bearer(self.headers))
            except perm.Refused as e:
                return self._json(401, {"error": str(e)})
            try:
                return desktops.resolve(p, asked, known=tuple(boards.apps))
            except perm.Refused as e:
                return self._json(403, {"error": str(e)})

        def _record_outsider(self, a, desktop):
            """A signed-in person turned away from another desktop's Decide: that desktop's Ledger says so.
            Runs BEFORE the 403 goes out, so the entry is on disk when the caller has the answer."""
            act = a.get("decision") if self.path == "/decide" else None
            if self.path == "/say":
                t = str(a.get("text", "")).strip().lower()
                act = next((v for k, v in (("approve", "approve"), ("deny", "deny"), ("refuse", "deny"),
                                           ("reject", "deny")) if t.startswith(k)), None)
            if desktop not in boards.apps or act not in ("approve", "deny"):
                return
            try:
                p = self._signed_in(web.bearer(self.headers))
            except perm.Refused:
                return                                  # no name to sign for
            try:
                desktops.resolve(p, desktop, known=tuple(boards.apps))
            except perm.Refused as why:
                app, lock = boards.get(desktop)
                with lock:
                    app.refused_try(act, a.get("id", "unnamed"), p, why)
                top.anchor(desktop, app.ledger)

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            got = brand.font(u.path) or web.artwork(u.path)    # fonts and artwork hold no data: no sign-in
            if got and self.headers.get("Host", "").split(":")[0] in HOSTS:
                return self._send(200, *got)
            if u.path in ("/setup", "/setup/options"):
                return self._setup()
            if u.path == "/" and web.is_browser(self.headers) and self._front_page():
                return
            if u.path == "/workspace":
                who = self._who(None)
                if who is None:
                    return
                try:
                    return self._json(200, everywhere(who[0]))
                except OSError as e:
                    return self._json(503, {"error": str(e)})
            who = self._who(q.get("desktop", [None])[0])
            if who is None:
                return
            if u.path == "/desktops":
                own = desktops.personal_key(who[0])
                return self._json(200, {"desktops": desktops.group_desktops(who[0]) + ([desktops.MINE] if own else [])})
            if u.path == "/":
                html = server.page(os.path.join(server.HERE, "mockup.html"))
                own = desktops.personal_key(who[0])
                html = first_run.home(html, setup, desktops.group_desktops(who[0]) + ([desktops.MINE] if own else []))
                html = places.page(admin.page(settings_api.page(html)))
                html = truth.page(html)                             # after every other rewrite of the page
                if self.headers.get("Authorization") is None:       # signed in by cookie: keep it fresh
                    html = html.replace(b"</body>", web.RENEW + b"</body>") if b"</body>" in html else html + web.RENEW
                return self._send(200, html, "text/html")
            if u.path == "/admin":
                try:
                    return self._json(200, office.view(who[0]))
                except perm.Refused as e:
                    return self._json(403, {"error": str(e)})
                except OSError as e:
                    return self._json(503, {"error": str(e)})
            if u.path == "/settings":
                return self._json(200, settings_api.view(top.settings, who[0]))
            if u.path in ("/team", "/meetings"):
                try:
                    app, lock = boards.get(who[1])
                    offer_group(app, lock, *who)
                    return self._json(200, team.get(app, lock, who[0], who[1], u.path, q))
                except perm.Refused as e:
                    return self._json(403, {"error": str(e)})
                except (OSError, ConnectionError) as e:
                    return self._json(503, {"error": str(e)})
            if u.path in ("/inbox", "/calendar", "/files"):
                try:
                    app, lock = boards.get(who[1])
                    offer_group(app, lock, *who)
                    return self._json(200, places.get(u.path, app, lock, *who, DATA, u.query))
                except perm.Refused as e:
                    return self._json(409, {"error": str(e)})
                except (OSError, ConnectionError) as e:
                    return self._json(503, {"error": str(e)})
                finally:
                    if who[1] in boards.apps:
                        top.anchor(who[1], boards.get(who[1])[0].ledger)
            if u.path not in ("/state", "/board"):
                return self._json(404, {"error": "no such path"})
            try:
                app, lock = boards.get(who[1])
                offer_group(app, lock, *who)
            except (OSError, ConnectionError) as e:
                return self._json(503, {"error": str(e)})
            with lock:
                if u.path == "/board":
                    shown = board.board(app, who[1], int(q.get("after", ["-1"])[0]), who[0])
                    return self._json(200, dict(shown, outages=watch.down()))
                job = next(reversed(app.jobs.values()), None)
                after = int(q.get("after", ["-1"])[0])
                self._json(200, {
                    "desktop": who[1], "job": job and {"id": job.id, "state": job.state, "evidence": job.evidence},
                    "jobs": {j.id: j.state for j in app.jobs.values()},
                    "text": app.plan[job.id]["text"] if job else "", "open": list(app.board.decide),
                    "answers": answer.shown(app),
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

        def _meeting_hook(self):
            """LiveKit's door: no person signs in here, the meeting server's signature does."""
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 < size <= 65536:
                return self._json(400, {"error": "bad size"})
            key, _, secret = os.environ["LIVEKIT_KEYS"].partition(":")
            try:
                got = meeting.hook(key.strip(), secret.strip(), self.headers.get("Authorization", ""),
                                   self.rfile.read(size))
            except perm.Refused as e:
                return self._json(401, {"error": str(e)})
            except (ValueError, KeyError, TypeError):
                return self._json(400, {"error": "not a meeting event"})
            if got is None or got[0] not in boards.apps:
                return self._json(200, {"recorded": False})
            app, lock = boards.get(got[0])
            with lock:
                done = meeting.joined(app.ledger, *got)
                top.anchor(got[0], app.ledger)
            self._json(200, {"recorded": done})

        def do_POST(self):
            if self.path == "/meeting/hook":
                return self._meeting_hook()
            if self.path == "/setup":
                return self._setup()
            if self.path in ("/signin", "/signin/renew", "/signout"):
                return self._sign_in()
            if self.headers.get("Content-Type") != "application/json":
                return self._json(403, {"error": "JSON only"})
            try:
                a = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
                asked = a.get("desktop")
                if asked is not None and not isinstance(asked, str):
                    raise ValueError("desktop")
            except (ValueError, AttributeError):
                return self._json(400, {"error": "not a JSON object"})
            self._record_outsider(a, asked)
            who = self._who(asked)
            if who is None:
                return
            p, desktop = who
            reply, app = {}, None
            try:
                if self.path == "/say" and str(a.get("text", "")).strip().rstrip(".!").lower() in EVERY:
                    return self._json(200, everywhere(p))
                if self.path == "/settings":
                    return self._json(200, settings_api.change(top.settings, p, a["key"], a["value"]))
                if self.path == "/admin/role":
                    return self._json(200, {"held": office.ask(p, a["user"], a["role"])})
                if self.path == "/admin/decide":
                    return self._json(200, office.decide(p, a["id"], a["decision"]))
                app, lock = boards.get(desktop)
                offer_group(app, lock, p, desktop)
                if self.path == "/meeting/token":
                    key, _, secret = os.environ["LIVEKIT_KEYS"].partition(":")
                    reply = {"token": meeting.agent_token(key.strip(), secret.strip(), app.agent_for(p),
                                                          desktop, a["room"])}
                elif self.path.startswith("/team/") or self.path in ("/meeting/start", "/meeting/invite"):
                    reply = team.post(app, lock, lambda: top.anchor(desktop, app.ledger), p, desktop, self.path, a)
                elif self.path in places.PATHS:
                    reply = places.post(self.path, app, lock, p, desktop, DATA, a)
                elif self.path == "/say" and answer.question(a.get("text")):
                    job, said = answer.ask(app, lock, lambda: top.anchor(desktop, app.ledger), a["text"], p,
                                           desktop, model.Model())
                    reply = {"said": said, "job": job.id}
                elif self.path == "/model/ask":
                    asked = model.Model()            # the one setting, chosen at setup or in Settings
                    reply = {"said": asked.generate(p, desktop, str(a["text"])), "model": asked.name}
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
            finally:                        # before any answer: what the caller is told of is anchored
                if app is not None:
                    top.anchor(desktop, app.ledger)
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
    bad = workspace.problems(DATA)
    for why in bad:
        print("FAILED:", why)
    saved = desktops.Desktops(DATA).saved()
    if os.path.exists(os.path.join(DATA, workspace.FOLDER, "ledger.jsonl")):
        saved.append(workspace.FOLDER)
    return max([verify.main([os.path.join(DATA, d)]) for d in saved] + [1 if bad else 0])

if __name__ == "__main__":
    sys.exit(health() if sys.argv[1:] == ["health"] else main())
