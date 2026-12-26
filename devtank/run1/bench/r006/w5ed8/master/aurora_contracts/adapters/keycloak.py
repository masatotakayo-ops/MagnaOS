from .. import need

GROUP_ROLE = {"aurora-owners": "owner", "aurora-admins": "admin",
              "aurora-members": "member", "aurora-viewers": "viewer"}
ORDER = ("guest", "viewer", "member", "admin", "owner")


def principal(claims):
    """Verified token claims to an AURORA principal. No listed group means guest."""
    need(claims.get("sub"), "token has no subject")
    roles = [GROUP_ROLE[g] for g in claims.get("groups", ()) if g in GROUP_ROLE]
    return {"id": claims["sub"], "role": max(roles, key=ORDER.index, default="guest")}
