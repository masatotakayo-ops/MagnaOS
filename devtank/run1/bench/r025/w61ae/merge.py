import sys
M = sys.argv[1]
def sub(f, old, new, n=1):
    p = M + "/" + f; s = open(p).read()
    assert s.count(old) == n, (f, old, s.count(old))
    open(p, "w").write(s.replace(old, new))

S = "deploy/staging/slice_service.py"
sub(S, "from aurora_slice import answer, board, brand, core, desktops, meeting, mocks, model, server, verify, web, workspace\nimport keycloak\n",
       "from aurora_slice import (answer, board, brand, core, desktops, first_run, meeting, mocks, model, server, settings_api,\n                          verify, web, workspace)\nimport keycloak, keycloak_setup\n")
sub(S, "    top = workspace.Workspace(DATA)\n", "    top = workspace.Workspace(DATA)\n    # one value, one store: every model question reads the holder at the moment it is asked\n    model.chosen = lambda: settings_api.stored(top.settings, settings_api.MODEL)\n")
sub(S, "    class H(BaseHTTPRequestHandler):\n", '''    setup = first_run.FirstRun(top, keycloak_setup.KeycloakSetup(os.environ.get("AURORA_SETUP_SECRET", "")),
                               os.environ.get("AURORA_SETUP_CODE", ""), settings_api.models)

    class H(BaseHTTPRequestHandler):
''')
sub(S, '        def _front_page(self):\n', '''        def _setup(self):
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
                html = server.page(os.path.join(server.HERE, "mockup.html"))
                return self._send(200, first_run.wizard(html, script), "text/html")
            except (perm.Refused, ValueError) as e:
                return self._json(409, {"error": str(e)})
            except OSError as e:
                return self._json(503, {"error": str(e)})

        def _front_page(self):
''')
sub(S, '                    return True\n                self._send(200, web.SIGNIN, "text/html")\n', '''                    return True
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
''')
sub(S, '            if u.path == "/" and web.is_browser', '            if u.path in ("/setup", "/setup/options"):\n                return self._setup()\n            if u.path == "/" and web.is_browser')
sub(S, '''                html = server.page(os.path.join(server.HERE, "mockup.html"))
                if self.headers.get("Authorization") is None:''', '''                html = settings_api.page(server.page(os.path.join(server.HERE, "mockup.html")))
                own = desktops.personal_key(who[0])
                html = first_run.home(html, setup, desktops.group_desktops(who[0]) + ([desktops.MINE] if own else []))
                if self.headers.get("Authorization") is None:''')
sub(S, '            if u.path not in ("/state", "/board"):', '            if u.path == "/settings":\n                return self._json(200, settings_api.view(top.settings, who[0]))\n            if u.path not in ("/state", "/board"):')
sub(S, '                return self._meeting_hook()\n', '                return self._meeting_hook()\n            if self.path == "/setup":\n                return self._setup()\n')
sub(S, '                    return self._json(200, everywhere(p))\n', '                    return self._json(200, everywhere(p))\n                if self.path == "/settings":\n                    return self._json(200, settings_api.change(top.settings, p, a["key"], a["value"]))\n')
sub(S, '                    reply = {"said": model.Model().generate(p, desktop, str(a["text"]))}\n', '                    asked = model.Model()\n                    reply = {"said": asked.generate(p, desktop, str(a["text"])), "model": asked.name}\n')

sub("aurora_slice/model.py", "class Model:\n", 'def chosen():\n    """The workspace\'s model choice, empty for the deployment default. The service points this at the holder."""\n    return ""\n\nclass Model:\n')
sub("aurora_slice/model.py", 'self.name = name or os.environ', 'self.name = name or chosen() or os.environ')

D = "deploy/staging/model.py"
sub(D, "class H(BaseHTTPRequestHandler):", 'STAND_INS = [NAME, "stand-in-b", "stand-in-c"]   # names, so a change of model can be seen; none is a model\n\nclass H(BaseHTTPRequestHandler):')
sub(D, 'json.dumps({"models": [{"name": NAME}]})', 'json.dumps({"models": [{"name": n} for n in STAND_INS]})')
sub(D, '''{"model": NAME, "done": True, "response": "STAND-IN: no model ran. Prompt %s received." %
                 hashlib.sha256(str(json.loads(body).get("prompt")).encode()).hexdigest()[:12]}).encode()''',
       '''{"model": json.loads(body).get("model") or NAME, "done": True,
                 "response": "STAND-IN: no model ran. Asked for %s. Prompt %s received." %
                 (json.loads(body).get("model") or NAME,
                  hashlib.sha256(str(json.loads(body).get("prompt")).encode()).hexdigest()[:12])}).encode()''')

# THE LAW: the wizard writes its model through the holder that Settings writes, and keeps no copy.
F = "aurora_slice/first_run.py"
sub(F, '                self.top.settings.set("sys.airgap", owner, True, src="settings")\n', '''                self.top.settings.set("sys.airgap", owner, True, src="settings")
            self.top.settings.set("sys.model", owner, plan["model"], src="settings")
''')
sub(F, 'model=plan["model"], owner=made[0],', 'owner=made[0],')
sub("tests/test_setup.py", 'assert again.done and again.record["model"] == "m1" and', 'assert again.done and "model" not in again.record and again.top.settings.values[("sys.model", "workspace")] == "m1" and')

C = "deploy/compose.yaml"
sub(C, "      JAVA_OPTS_KC_HEAP:", "      AURORA_SETUP_SECRET: ${AURORA_SETUP_SECRET:-}\n      JAVA_OPTS_KC_HEAP:")
sub(C, '"./staging/realm.json:/opt', '"${AURORA_REALM:-./staging/realm.json}:/opt')
sub(C, "      AURORA_BUZZ: live\n", "      AURORA_BUZZ: live\n      # First-run setup: the code the installer types, and the service client that creates people.\n      AURORA_SETUP_CODE: ${AURORA_SETUP_CODE:-}\n      AURORA_SETUP_SECRET: ${AURORA_SETUP_SECRET:-}\n")
U = "deploy/up.sh"
sub(U, "AURORA_BUZZ_SEED; do", "AURORA_BUZZ_SEED AURORA_SETUP_CODE AURORA_SETUP_SECRET; do")
sub(U, '>> .env\n    if [ "$(uname)" = Darwin ]', '>> .env\n    # An empty server with the setup wizard: AURORA_REALM=./staging/realm_empty.json sh deploy/up.sh\n    if [ -n "${AURORA_REALM:-}" ]; then echo "AURORA_REALM=$AURORA_REALM" >> .env; fi\n    if [ "$(uname)" = Darwin ]')
