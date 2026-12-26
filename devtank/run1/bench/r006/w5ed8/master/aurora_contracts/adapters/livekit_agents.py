from .. import need

BLOCKED = ("livekit-local-inference",)


def check_packages(names):
    bad = [n for n in names if n.lower().replace("_", "-") in BLOCKED]
    need(not bad, f"blocked package: {bad}")
    return list(names)
