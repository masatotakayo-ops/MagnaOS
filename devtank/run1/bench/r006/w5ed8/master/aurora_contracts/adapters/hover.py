def verdict(declared_effect, keyword_hit):
    """Declared effects are held. Keyword rules may only add holds, never remove one."""
    return "hold" if declared_effect or keyword_hit else "allow"
