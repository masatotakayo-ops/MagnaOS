"""LiveKit agents framework (from E0034): the local inference package is never installed."""
from .. import permissions as perm

BLOCKED = ("livekit-local-inference",)

def check_packages(names):
    bad = [n for n in names if n.lower().replace("_", "-") in BLOCKED]
    if bad:
        raise perm.Refused("blocked package: %s" % bad)
    return list(names)
