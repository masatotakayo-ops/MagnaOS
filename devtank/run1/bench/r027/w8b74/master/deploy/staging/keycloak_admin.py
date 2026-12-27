"""The Keycloak port of aurora_slice/admin.py, over the admin REST API as the setup service client."""
from aurora_contracts import permissions as perm
from keycloak_setup import KeycloakSetup

class KeycloakAdmin(KeycloakSetup):
    def _get(self, path):
        return self._need((200,), "GET", path)[1]

    def groups(self):
        return [g["name"] for g in self._get("/groups?max=200")]

    def users(self):
        out = []
        for u in self._get("/users?max=200"):
            roles = [r["name"] for r in self._get("/users/%s/role-mappings/realm" % u["id"]) if r["name"] in perm.ROLES]
            out.append({"id": u["id"], "username": u["username"],
                        "name": " ".join(x for x in (u.get("firstName"), u.get("lastName")) if x) or u["username"],
                        "role": roles[0] if len(roles) == 1 else "none",
                        "desktops": sorted(g["name"] for g in self._get("/users/%s/groups" % u["id"]))})
        return out

    def set_role(self, uid, role):
        path = "/users/%s/role-mappings/realm" % uid
        old = [r for r in self._get(path) if r["name"] in perm.ROLES]
        new = self._get("/roles/" + role)
        if old:
            self._need((204,), "DELETE", path, old)
        self._need((204,), "POST", path, [new])
