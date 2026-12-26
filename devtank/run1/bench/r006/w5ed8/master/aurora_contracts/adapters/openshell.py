from .. import need

KEY_MARKS = ("KEY", "TOKEN", "SECRET", "PASSWORD")


def sandbox_spec(env, egress=()):
    """No model keys inside the sandbox, and no network unless listed."""
    need(not [n for n in env if any(m in n.upper() for m in KEY_MARKS)], "secret in sandbox")
    need("*" not in egress, "open egress refused")
    return {"env": dict(env), "egress": list(egress)}
