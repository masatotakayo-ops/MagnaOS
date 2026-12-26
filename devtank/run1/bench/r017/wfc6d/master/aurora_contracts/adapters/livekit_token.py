"""A LiveKit join token for an agent. It listens only: it may not publish media or data, and holds no room
admin right, so anything the agent sends still goes through the LiveKit adapter and the gate."""
import base64, hashlib, hmac, json, time
from .. import permissions as perm

def sign(claims, secret):
    def b64(b):
        return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
    head = b64(b'{"alg":"HS256","typ":"JWT"}') + "." + b64(json.dumps(claims).encode())
    return head + "." + b64(hmac.new(secret.encode(), head.encode(), hashlib.sha256).digest())

def agent_token(p, desktop, room, places, key, secret, ttl=600, now=None):
    """places: the workspace's own record of rooms, name -> permissions.Place."""
    now = int(time.time() if now is None else now)
    if p is None or not p.authenticated or p.kind != "agent":
        raise perm.Refused("only a signed-in agent gets an agent token")
    perm.enter(p, desktop, places.get(room))
    perm.check(p, "read", desktop, data_class=places[room].label)
    return sign({"iss": key, "sub": p.id, "nbf": now - 5, "exp": now + ttl, "kind": "agent",
                 "video": {"roomJoin": True, "room": room, "canSubscribe": True, "canPublish": False,
                           "canPublishData": False, "hidden": False}}, secret)
