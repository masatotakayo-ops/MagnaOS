"""Settings schema: one service, write-through to the owning part, locks, ledger, and undo."""
import json, os
from . import permissions as perm

with open(os.path.join(os.path.dirname(__file__), "data", "settings.json")) as f:
    CATALOG = {s["key"]: s for s in json.load(f)}

SCOPES = ("device", "me", "desktop", "workspace")
OWNERS = ("AURORA", "AgentVerse", "Keycloak", "Buzz", "LiveKit", "NOCA", "Tauri", "Freefall", "Skyfall")

class Settings:
    def __init__(self, ledger, writers, locks=None):
        """writers: owner -> callable(key, value) using that part's own interface."""
        self.ledger, self.writers, self.values, self.history = ledger, writers, {}, []
        # lock record {"value", "by"}: the schema's "lock" field, then what lock_state() saved
        self.locks = {k: dict(s["lock"]) for k, s in CATALOG.items() if s["lock"]}
        for k, rec in (locks or {}).items():
            if k not in CATALOG or set(rec) != {"value", "by"}:
                raise perm.Refused("bad lock record: %s" % k)
            self.locks[k] = dict(rec)

    def lock_state(self):
        """Plain data to store; hand it back as locks= after a restart."""
        return {k: dict(v) for k, v in self.locks.items()}

    def get(self, key, p, desktop=None):
        """The value in force: the lock, else what this slot holds, else the schema default."""
        s = CATALOG.get(key)
        if s is None:
            raise perm.Refused("unknown setting: %s" % key)
        if p is None or not p.authenticated:
            raise perm.Refused("not signed in")
        if key in self.locks:
            return self.locks[key]["value"]
        if s["scope"] == "desktop":
            where = desktop or (key.split(".")[1] if key.startswith("desk.") else "")
            if not where:
                raise perm.Refused("name the desktop")
        else:
            where = p.id if s["scope"] in ("me", "device") else "workspace"
        return self.values.get((key, where), s["default"])

    def reset(self, key, p, desktop=None):
        """Put the schema default back through set(), so locks and rights still apply."""
        s = CATALOG.get(key)
        if s is None or s["default"] is None:
            raise perm.Refused("no default for %s" % key)
        self.set(key, p, s["default"], desktop)
        return s["default"]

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
        self.set(key, p, value, desktop)   # a failed write leaves the old lock in place
        self.locks[key] = {"value": value, "by": p.id}

    def set(self, key, p, value, desktop=None):
        s, slot, admin = self._slot(key, p, desktop)
        if key in self.locks and p.role not in ("Owner", "Admin"):
            raise perm.Refused("locked by an admin")
        owner = s["owner"]
        if owner != "AURORA":
            if owner not in self.writers:
                raise perm.Refused("no writer for %s; refusing to store a copy" % owner)
            self.writers[owner](key, value)   # write first: a failed write changes nothing
        old = self.values.get(slot)
        self.values[slot] = value
        self.history.append((slot, old, value, owner))
        if key in self.locks:   # an admin changed a locked setting: it stays locked, at the new value
            self.locks[key] = {"value": value, "by": p.id}
        self.ledger.emit("setting.changed", p.id, desktop or "workspace",
                         data={"key": key, "value": value})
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
