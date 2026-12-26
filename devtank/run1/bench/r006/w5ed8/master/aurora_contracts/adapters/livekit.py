from .. import need


def agent_grant(room, identity):
    need(room and identity, "room and identity needed")
    return {"room": room, "identity": identity, "roomJoin": True, "hidden": False}


def start_recording(present, consented):
    need(present and set(present) <= set(consented), "everyone must consent")
    return True
