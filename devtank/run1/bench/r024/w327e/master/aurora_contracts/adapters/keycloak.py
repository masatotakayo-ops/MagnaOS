"""Keycloak Admin REST (from its published OpenAPI file: documentation, not run here)."""
from urllib.parse import quote
from .base import Adapter, Op

class Keycloak(Adapter):
    component = "keycloak"
    ops = (
        Op("list_people", "read", "keycloak.list_users", "Show the people", ("realm",)),
        Op("add_person", "access", "keycloak.create_user", "Add this person", ("realm", "body")),
        Op("change_person", "access", "keycloak.update_user", "Change their profile", ("realm", "user", "body")),
        Op("sign_out", "access", "keycloak.logout_user", "Sign them out everywhere", ("realm", "user")),
        Op("add_to_group", "access", "keycloak.join_group", "Add them to the group", ("realm", "user", "group")),
    )
    HTTP = {"list_people": ("GET", "/admin/realms/{realm}/users"),
            "add_person": ("POST", "/admin/realms/{realm}/users"),
            "change_person": ("PUT", "/admin/realms/{realm}/users/{user}"),
            "sign_out": ("POST", "/admin/realms/{realm}/users/{user}/logout"),
            "add_to_group": ("PUT", "/admin/realms/{realm}/users/{user}/groups/{group}")}

    def build(self, op, args):
        method, path = self.HTTP[op.name]
        path = path.format(**{k: quote(str(v), safe="") for k, v in args.items() if k != "body"})
        return {"method": method, "path": path, "body": args.get("body")}
