"""Keycloak (sign-in). Admin REST calls from its published reference: documentation, not run here."""
from .base import BaseAdapter, read, act

B = "/admin/realms/{realm}"
def doc(method, path, fn, effects=()):
    wire = "%s %s%s" % (method, B, path)
    return fn(wire) if fn is read else act(wire, effects)

class Adapter(BaseAdapter):
    name, version = "keycloak", "documentation"
    OPS = {"users.list": doc("GET", "/users", read), "users.create": doc("POST", "/users", act, ["access"]),
           "users.update": doc("PUT", "/users/{user-id}", act, ["access"]),
           "users.delete": doc("DELETE", "/users/{user-id}", act, ["delete"]),
           "users.logout": doc("POST", "/users/{user-id}/logout", act, ["access"]),
           "groups.list": doc("GET", "/groups", read), "groups.create": doc("POST", "/groups", act, ["access"]),
           "idp.create": doc("POST", "/identity-provider/instances", act, ["access"])}
