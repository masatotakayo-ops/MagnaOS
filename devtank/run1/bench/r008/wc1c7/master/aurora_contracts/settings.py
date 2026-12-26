"""Settings schema: one service, write-through to the owning part, locks, ledger, and undo."""
import json, os
from . import permissions as perm

with open(os.path.join(os.path.dirname(__file__), "data", "settings.json")) as f:
    CATALOG = {s["key"]: s for s in json.load(f)}

SCOPES = ("device", "me", "desktop", "workspace")
OWNERS = ("AURORA", "AgentVerse", "Keycloak", "Buzz", "LiveKit", "NOCA", "Tauri", "Freefall", "Skyfall")

class Settings:
    def __init__(self, ledger, writers):
        """writers: owner -> callable(key, value) using that part's own interface."""
        self.ledger, self.writers, self.values, self.locks, self.history = ledger, writers, {}, {}, []   # locks: key -> {value, by}

    @staticmethod
    def find(text):
        t = text.lower()
        return sorted(k for k, s in CATALOG.items() if t in k.lower() or t in s["label"].lower())

    def _slot(self, key, p, desktop):
        s = CATALOG.get(key)
        if s is None:
            raise perm.Refused("unknown setting: %s" % key)
        if p is None or not p.authenticated:
            raise perm.Refused("not signed in")
        scope = s["scope"]
        if scope == "desktop":
            where = desktop or (key.split(".")[1] if key.startswith("desk.") else "")
            if not where:
                raise perm.Refused("name the desktop")
        else:
            where = p.id if scope in ("me", "device") else "workspace"
        admin = p.role in ("Owner", "Admin") or (scope == "desktop" and where in p.admin_of)
        if (s["adminOnly"] or scope in ("workspace", "desktop")) and not admin:
            raise perm.Refused("only an admin changes this")
        if p.kind == "agent":
            raise perm.Refused("an agent asks for a change; a person applies it")
        return s, (key, where), admin

    def lock(self, key, p, value, desktop=None):
        if p.role not in ("Owner", "Admin"):
            raise perm.Refused("only an admin locks")
        previous = self.locks.pop(key, None)
        try:
            self.set(key, p, value, desktop)
        except Exception:
            if previous is not None:
                self.locks[key] = previous
            raise
        self.locks[key] = {"value": value, "by": p.id}

    def get(self, key, p, desktop=None):
        """The locked value, else this slot's value, else the default."""
        s = CATALOG.get(key)
        if s is None:
            raise perm.Refused("unknown setting: %s" % key)
        if p is None or not p.authenticated:
            raise perm.Refused("not signed in")
        if key in self.locks:
            return self.locks[key]["value"]
        scope = s["scope"]
        if scope == "desktop":
            where = desktop or (key.split(".")[1] if key.startswith("desk.") else "")
        else:
            where = p.id if scope in ("me", "device") else "workspace"
        return self.values.get((key, where), s["default"])

    def reset(self, key, p, desktop=None):
        if key not in CATALOG:
            raise perm.Refused("unknown setting: %s" % key)
        return self.set(key, p, CATALOG[key]["default"], desktop)

    def schema(self, key):
        """The catalog entry with its live lock record."""
        return dict(CATALOG[key], lock=self.locks.get(key))

    def dump(self):
        """Everything that must survive a restart, as JSON-safe data."""
        return {"values": [[k, w, v] for (k, w), v in sorted(self.values.items())], "locks": self.locks}

    def load(self, saved):
        unknown = [k for k in saved["locks"] if k not in CATALOG]
        if unknown:
            raise perm.Refused("unknown setting: %s" % unknown)
        self.values = {(k, w): v for k, w, v in saved["values"]}
        self.locks = {k: dict(v) for k, v in saved["locks"].items()}

    def set(self, key, p, value, desktop=None):
        s, slot, admin = self._slot(key, p, desktop)
        # only a workspace Owner or Admin changes a locked value; a desktop delegate does not
        if key in self.locks and p.role not in ("Owner", "Admin"):
            raise perm.Refused("locked by an admin")
        owner = s["owner"]
        if owner != "AURORA":
            if owner not in self.writers:
                raise perm.Refused("no writer for %s; refusing to store a copy" % owner)
            self.writers[owner](key, value)   # write first: a failed write changes nothing
        old = self.values.get(slot)
        was = self.locks[key]["value"] if key in self.locks else (old if old is not None else s["default"])
        self.values[slot] = value
        if key in self.locks:
            self.locks[key] = {"value": value, "by": p.id}
        self.history.append((slot, old, value, owner))
        self.ledger.emit("setting.changed", p.id, desktop or "workspace",
                         data={"key": key, "from": was, "to": value, "src": "settings"})
        return len(self.history) - 1

    def undo(self, n, p):
        slot, old, _new, _owner = self.history[n]
        if self.values.get(slot) != _new:
            raise perm.Refused("changed since; undo the later change first")
        if old is None:
            raise perm.Refused("no earlier value recorded")
        key, where = slot
        if CATALOG[key]["scope"] in ("me", "device") and where != p.id:
            raise perm.Refused("only its owner undoes a personal setting")
        return self.set(key, p, old, where if CATALOG[key]["scope"] == "desktop" else None)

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
