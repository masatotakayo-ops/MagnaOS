"""LiveKit join tokens for agents (HS256, as LiveKit's server SDKs make them). An agent is always
visible: hidden is never set. The room name carries the desktop, so a token cannot cross desktops."""
import base64, hashlib, hmac, json, time
from aurora_contracts import permissions as perm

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
                               "kind": "agent", "video": {"roomJoin": True, "room": room, "hidden": False,
                                                         "canPublish": False, "canPublishData": False}})
