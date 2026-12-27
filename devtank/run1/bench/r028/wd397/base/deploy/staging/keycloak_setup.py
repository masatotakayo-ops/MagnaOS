"""The Keycloak port of first_run over the real admin REST API, signed in as the service client
aurora-setup (realm-management: manage-users, view-users, view-realm). Not the master admin."""
import json, urllib.error, urllib.parse, urllib.request
import keycloak

ADMIN = keycloak.ISSUER.replace("/realms/", "/admin/realms/")

class KeycloakSetup:
    def __init__(self, secret):
        self.secret = secret

    def _call(self, method, path, body=None):
        form = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": "aurora-setup",
                                       "client_secret": self.secret}).encode()
        try:
            with urllib.request.urlopen(keycloak.ISSUER + "/protocol/openid-connect/token", form, timeout=60) as r:
                token = json.load(r)["access_token"]
            req = urllib.request.Request(ADMIN + path, None if body is None else json.dumps(body).encode(),
                                         {"Authorization": "Bearer " + token, "Content-Type": "application/json"},
                                         method=method)
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
                return r.status, (json.loads(raw) if raw else None), r.headers
        except urllib.error.HTTPError as e:
            return e.code, None, e.headers

    def _need(self, ok, method, path, body=None):
        code, out, headers = self._call(method, path, body)
        if code not in ok:
            raise OSError("Keycloak answered %d to %s %s" % (code, method, path))
        return code, out, headers

    def has_users(self):
        """People only: Keycloak leaves service accounts out of this list. No service client in the
        realm means this server was not prepared for setup, so it counts as not empty."""
        code, out, _ = self._call("GET", "/users?max=1")
        if code in (400, 401, 403):
            return True
        if code != 200:
            raise OSError("Keycloak answered %d to the user list" % code)
        return bool(out)

    def add_group(self, name):
        self._need((201, 409), "POST", "/groups", {"name": name})

    def add_user(self, person):
        first, _, last = person["name"].partition(" ")
        body = {"username": person["username"], "email": person["email"], "emailVerified": True, "enabled": True,
                "firstName": first, "lastName": last or first, "requiredActions": [],
                "groups": ["/" + d for d in person["desktops"]],
                "credentials": [{"type": "password", "value": person["password"], "temporary": False}]}
        code, _, headers = self._call("POST", "/users", body)
        if code == 409:                  # left by a setup that stopped half way: replace it
            _, found, _ = self._need((200,), "GET", "/users?exact=true&username=" + urllib.parse.quote(person["username"]))
            if found:
                self.delete_user(found[0]["id"])
            code, _, headers = self._call("POST", "/users", body)
        if code != 201:
            raise OSError("Keycloak answered %d creating %s" % (code, person["username"]))
        uid = headers["Location"].rsplit("/", 1)[1]
        try:
            _, role, _ = self._need((200,), "GET", "/roles/" + person["role"])
            self._need((204,), "POST", "/users/%s/role-mappings/realm" % uid, [role])
        except OSError:
            self.delete_user(uid)
            raise
        return uid

    def delete_user(self, uid):
        self._call("DELETE", "/users/" + uid)
