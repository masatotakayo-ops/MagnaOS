"""LiveKit join tokens for agents (HS256, as LiveKit's server SDKs make them). An agent is always
visible: hidden is never set. The room name carries the desktop, so a token cannot cross desktops."""
import base64, hashlib, hmac, json, time
from aurora_contracts import permissions as perm

def _unb64(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def token(key, secret, claims):
    msg = _b64(b'{"alg":"HS256","typ":"JWT"}') + "." + _b64(json.dumps(dict(claims, iss=key)).encode())
    return msg + "." + _b64(hmac.new(secret.encode(), msg.encode(), hashlib.sha256).digest())

def agent_token(key, secret, agent, desktop, room, life=600, now=None):
    if agent.kind != "agent":
        raise perm.Refused("this token is for agents")
    perm.check(agent, "write", desktop)
    if not room.startswith(desktop + "-"):
        raise perm.Refused("that room is on another desktop")
    now = int(now or time.time())
    return token(key, secret, {"sub": "agent:%s:%s" % (desktop, agent.id), "nbf": now - 5, "exp": now + life,
                               "kind": "agent", "video": {"roomJoin": True, "room": room, "hidden": False}})

def hook(key, secret, auth, body, now=None):
    """LiveKit's signed webhook -> (desktop, agent id, room, join time), or None for any other event.
    Only 'participant_joined' counts: LiveKit sends it when the media connection is up, not when a
    token is issued or the signal socket opens. Raises Refused unless LiveKit signed these bytes."""
    try:
        head, claims, sig = auth.split(".")
        good = hmac.new(secret.encode(), (head + "." + claims).encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(good, _unb64(sig)):
            raise ValueError("signature")
        c = json.loads(_unb64(claims))
        if c["iss"] != key or not c["nbf"] - 60 <= (now or time.time()) <= c["exp"]:
            raise ValueError("issuer or time")
        if base64.b64decode(c["sha256"]) != hashlib.sha256(body).digest():
            raise ValueError("body")
    except (ValueError, KeyError, TypeError) as e:
        raise perm.Refused("not signed by the meeting server: %s" % e)
    ev = json.loads(body)
    if ev.get("event") != "participant_joined":
        return None
    who, room = ev["participant"], ev["room"]["name"]
    part = who["identity"].split(":", 2)
    if len(part) != 3 or part[0] != "agent" or not room.startswith(part[1] + "-"):
        return None
    return part[1], part[2], room, int(who["joinedAtMs"]) / 1000

def joined(ledger, desktop, agent, room, ts):
    """One signed meeting.join per join. LiveKit may deliver twice; the Ledger itself remembers."""
    if any(e["type"] == "meeting.join" and (e["desktop"], e["actor"], e["ts"], e["data"]["id"])
           == (desktop, agent, ts, room) for e in ledger.events):
        return False
    ledger.emit("meeting.join", agent, desktop, data={"id": room, "name": room, "plat": "livekit"}, ts=ts)
    return True
