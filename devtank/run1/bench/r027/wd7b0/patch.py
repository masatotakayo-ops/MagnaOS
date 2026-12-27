import sys
def sub(p, a, b):
    s = open(p).read(); assert s.count(a) == 1, (p, a); open(p, "w").write(s.replace(a, b))
p = "aurora_slice/admin.py"
sub(p, '''kc is the Keycloak port: users() -> [{id, username, name, role, desktops}], groups(), set_role(id, role)."""''',
'''kc is the Keycloak port: users() -> [{id, username, name, role, desktops}], groups(), set_role(id, role).

Two names for one person (found folding E0141 onto E0136): a token carries the Keycloak subject, but AURORA
knows a wizard-made person by user name (first_run.person). So the door reads the token BEFORE the rename,
the record is kept by subject, and everything a person sees or decides uses the AURORA name.
people is first_run's roster: name -> {sub, role, desktops}."""''')
sub(p, '''    def __init__(self, top, kc, boards, clock=time.time):
        """Make this before anything commits to the workspace Ledger."""
        self.top, self.kc, self.boards, self.clock = top, kc, boards, clock''',
'''    def __init__(self, top, kc, boards, clock=time.time, people=dict):
        """Make this before anything commits to the workspace Ledger."""
        self.top, self.kc, self.boards, self.clock, self.people = top, kc, boards, clock, people''')
sub(p, "    # ---- what the window shows\n", '''    # ---- names
    def _all(self):
        """Keycloak's people under the names AURORA uses; sub stays the Keycloak subject."""
        names = {r["sub"]: n for n, r in self.people().items()}
        return [dict(u, sub=u["id"], id=names.get(u["id"], u["id"])) for u in self.kc.users()]

    def roster(self, made):
        """The wizard's roster with the roles as they are now, for the code that reads roles from it."""
        return {n: dict(r, role=self.record[r["sub"]]["role"]) if r["sub"] in self.record else r
                for n, r in made.items()}

    # ---- what the window shows
''')
sub(p, "        users = self.kc.users()\n", "        users = self._all()\n")
sub(p, 'found = [u for u in self.kc.users() if u["id"] == uid]', 'found = [u for u in self._all() if u["id"] == uid]')
sub(p, '''            self._hold(x["user"], x["role"])          # refuse old tokens first: a failure here fails closed
            self.kc.set_role(x["user"], x["role"])
            self._hold(x["user"], x["role"])          # and count from when Keycloak has it''',
'''            self._hold(u["sub"], x["role"])           # refuse old tokens first: a failure here fails closed
            self.kc.set_role(u["sub"], x["role"])
            self._hold(u["sub"], x["role"])           # and count from when Keycloak has it''')
p = "deploy/staging/slice_service.py"
sub(p, "from aurora_slice import answer, ", "from aurora_slice import admin, answer, ")
sub(p, "import keycloak, keycloak_setup\n", "import keycloak, keycloak_admin, keycloak_setup\n")
sub(p, "    top.roster = setup.roster\n", '''    office = admin.Admin(top, keycloak_admin.KeycloakAdmin(os.environ.get("AURORA_SETUP_SECRET", "")), boards,
                         people=setup.roster)
    top.roster = lambda: office.roster(setup.roster())
''')
sub(p, "return setup.person(identity.authenticate(tok, keys, keycloak.ISSUER, keycloak.AUDIENCE, time.time()))",
"return setup.person(office.door(identity.authenticate(tok, keys, keycloak.ISSUER, keycloak.AUDIENCE, time.time()), tok))")
sub(p, "html = settings_api.page(html)", "html = admin.page(settings_api.page(html))")
sub(p, '            if u.path in ("/team", "/meetings"):\n', '''            if u.path == "/admin":
                try:
                    return self._json(200, office.view(who[0]))
                except perm.Refused as e:
                    return self._json(403, {"error": str(e)})
                except OSError as e:
                    return self._json(503, {"error": str(e)})
            if u.path in ("/team", "/meetings"):
''')
