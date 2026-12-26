from .. import need


def screen(text, rail):
    """Input screening. Only an explicit True from the rail passes; an error blocks."""
    try:
        ok = rail(text)
    except Exception:
        ok = False
    need(ok is True, "input blocked by screening")
    return text
