from . import need

ROLES = ("guest", "viewer", "member", "admin", "owner")
LEAST = {"read": "guest", "ask": "member", "write": "member", "send": "member",
         "delete": "member", "pay": "admin", "grant": "admin", "credentials": "admin"}
EFFECTS = {"write", "send", "delete", "pay", "grant", "credentials"}


def decide(principal, action, approved_by=None):
    """Return allow, hold, or deny. Anything unknown is denied."""
    if not principal or principal.get("role") not in ROLES or action not in LEAST:
        return "deny"
    if ROLES.index(principal["role"]) < ROLES.index(LEAST[action]):
        return "deny"
    if action in EFFECTS:
        if approved_by and not approved_by.get("agent") and approved_by.get("role") in ROLES[2:]:
            return "allow"
        return "hold"
    return "allow"
