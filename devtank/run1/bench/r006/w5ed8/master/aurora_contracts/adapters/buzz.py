from .. import need

DM_CAP = 9  # including the caller


def group_channel(kind, has_agents):
    need(kind in ("stream", "forum", "group"), "unknown channel type")
    need(not (kind == "group" and has_agents), "Buzz group channels refuse agents")
    return kind


def dm_members(caller, others):
    members = {caller, *others}
    need(2 <= len(members) <= DM_CAP, "direct message size out of range")
    return sorted(members)
