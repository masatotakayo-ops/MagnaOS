
# ---- value types and read-through ----------------------------------------------------------------
# A part that owns a setting is an object with read(key, where) and write(key, value, where).
# aur.gate is fixed on: every effect passes the gate (constitution III), so no value turns it off.
with open(os.path.join(os.path.dirname(__file__), "data", "setting_types.json")) as f:
    TYPES = json.load(f)

class Drift(perm.Refused):
    """The owning part does not hold the locked value."""
    def __init__(self, key, locked, actual):
        super().__init__("%s is locked to %r but its part holds %r" % (key, locked, actual))
        self.key, self.locked, self.actual = key, locked, actual

def fits(key, value):
    t = TYPES[key]
    kind = t["kind"]
    if kind == "fixed":
        return value is t["value"]
    if kind == "bool":
        return type(value) is bool
    if kind == "text":
        return type(value) is str
    if kind == "minutes":
        return type(value) is int and 0 <= value < 1440
    if kind == "choice":
        return any(type(value) is type(o) and value == o for o in t["of"])
    if kind == "range":
        if type(value) not in (int, float) or not t["min"] <= value <= t["max"]:
            return False
        steps = (value - t["min"]) / t["step"]
        return abs(steps - round(steps)) < 1e-9
    return False

def _typed(key, value):
    if not fits(key, value):
        raise perm.Refused("wrong value for %s: %r" % (key, value))
    return value

_Stored = Settings

class Settings(_Stored):
    def __init__(self, ledger, writers, *args, **kw):
        self.parts, self._at = writers, None
        super().__init__(ledger, {o: self._writer(part) for o, part in writers.items()}, *args, **kw)

    def _writer(self, part):
        if not hasattr(part, "write"):
            return part
        return lambda key, value: part.write(key, value, self._at)

    def _admit(self, key, p, value, desktop):
        self._at = self._slot(key, p, desktop)[1][1]   # permission first, then the value
        _typed(key, value)

    def set(self, key, p, value, desktop=None):
        self._admit(key, p, value, desktop)
        return super().set(key, p, value, desktop)

    def lock(self, key, p, value, desktop=None):
        self._admit(key, p, value, desktop)
        return super().lock(key, p, value, desktop)

    def get(self, key, p, desktop=None):
        """AURORA's own settings come from here; any other comes from the part that holds it."""
        stored = super().get(key, p, desktop)
        owner = CATALOG[key]["owner"]
        if owner == "AURORA":
            return _typed(key, stored)
        value = _typed(key, self._read(key, p, desktop))
        if key in self.locks and value != self.locks[key]["value"]:
            raise Drift(key, self.locks[key]["value"], value)
        return value

    def _read(self, key, p, desktop):
        s = CATALOG[key]
        part = self.parts.get(s["owner"])
        if not hasattr(part, "read"):
            raise perm.Refused("cannot read %s; not answering from a copy" % key)
        if s["scope"] == "desktop":
            where = desktop or (key.split(".")[1] if key.startswith("desk.") else "")
        else:
            where = p.id if s["scope"] in ("me", "device") else "workspace"
        return part.read(key, where)

    def undo(self, n, p):
        (key, where), _old, new, owner = self.history[n]
        if owner != "AURORA" and self._read(key, p, where if CATALOG[key]["scope"] == "desktop" else None) != new:
            raise perm.Refused("changed in its part since; not undoing")
        return super().undo(n, p)
