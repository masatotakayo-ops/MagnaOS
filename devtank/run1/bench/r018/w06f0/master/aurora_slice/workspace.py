"""A sentence from an Owner or Admin that names no desktop and belongs to no job applies on every
desktop they administer (E0097). Without this, "air-gap" reaches one engine and misses the others."""
import re

ONE_DESKTOP = re.compile(r"^(approve|start the worker|send it to|deny|refuse|reject|do not send it|"
                         r"run it again|chase|set the budget|raise the budget)\b", re.I)

def targets(apps, p, text):
    """The desktops the sentence applies to, or None: it belongs to one desktop."""
    mine = sorted(d for d in apps if d in p.desktops)
    if p.kind == "person" and p.role in ("Owner", "Admin") and len(mine) > 1 \
            and not ONE_DESKTOP.match(" ".join(str(text).split())):
        return mine
    return None
