"""NeMo Guardrails input screening (from E0034). Only an explicit True passes; an error blocks."""
from .. import permissions as perm

def screen(text, rail):
    try:
        ok = rail(text)
    except Exception:
        ok = False
    if ok is not True:
        raise perm.Refused("input blocked by screening")
    return text
