"""Settings schema: one service, write-through to the owning part, locks, ledger, and undo."""
import json, os
from . import permissions as perm

with open(os.path.join(os.path.dirname(__file__), "data", "settings.json")) as f:
    CATALOG = {s["key"]: s for s in json.load(f)}

SCOPES = ("device", "me", "desktop", "workspace")
OWNERS = ("AURORA", "AgentVerse", "Keycloak", "Buzz", "LiveKit", "NOCA", "Tauri", "Freefall", "Skyfall")

PERSONAL = ("me", "device")
BOSSES = ("Owner", "Admin")

class Settings:
    def __init__(self, ledger, writers, state=None, save=None, personal=False):
        """writers: owner -> callable(key, value) using that part's own interface.
        state: what save() was last given. With no state, a company starts with the schema's
        locks and a one-person workspace starts with none."""
        self.ledger, self.writers, self.save, self.history = ledger, writers, save, []
        if state is None:
            self.values = {}
            self.locks = {} if personal else {k: {"value": s["default"], "by": "company policy"}
                                              for k, s in CATALOG.items() if s["lock"] == "company"}
        else:
            unknown = [k for k in state["locks"] if k not in CATALOG]
            if unknown:
                raise perm.Refused("unknown setting: %s" % unknown)
            self.values = {(k, w): v for k, w, v in state["values"]}
            self.locks = {k: dict(v) for k, v in state["locks"].items()}

    def state(self):
        return {"values": [[k, w, v] for (k, w), v in self.values.items()],
                "locks": {k: dict(v) for k, v in self.locks.items()}}

    def _persist(self):
        if self.save:
            self.save(self.state())

    @staticmethod
    def find(text):
        t = text.lower()
        return sorted(k for k, s in CATALOG.items() if t in k.lower() or t in s["label"].lower())

    @staticmethod
    def _where(key, p, desktop):
        s = CATALOG.get(key)
        if s is None:
            raise perm.Refused("unknown setting: %s" % key)
        if p is None or not p.authenticated:
            raise perm.Refused("not signed in")
        if s["scope"] == "desktop":
            where = desktop or (key.split(".")[1] if key.startswith("desk.") else "")
            if not where:
                raise perm.Refused("name the desktop")
        else:
            where = p.id if s["scope"] in PERSONAL else "workspace"
        return s, where

    def _slot(self, key, p, desktop):
        s, where = self._where(key, p, desktop)
        scope = s["scope"]
        admin = p.role in BOSSES or (scope == "desktop" and where in p.admin_of)
        if (s["adminOnly"] or scope in ("workspace", "desktop")) and not admin:
            raise perm.Refused("only an admin changes this")
        if p.kind == "agent":
            raise perm.Refused("an agent asks for a change; a person applies it")
        return s, (key, where), admin

    def get(self, key, p, desktop=None):
        """The value in force: the lock, else what was set, else the default."""
        s, where = self._where(key, p, desktop)
        if s["scope"] == "desktop" and p.role not in BOSSES and where not in p.desktops | p.admin_of:
            raise perm.Refused("not your desktop")
        if key in self.locks:
            return self.locks[key]["value"]
        return self.values.get((key, where), s["default"])

    def lock(self, key, p, value, desktop=None):
        if p is None or p.role not in BOSSES:
            raise perm.Refused("only an admin locks")
        n = self._change(key, p, value, desktop, policy=True)
        self.locks[key] = {"value": value, "by": p.id}
        self._persist()
        return n

    def unlock(self, key, p):
        if p is None or not p.authenticated or p.kind != "person" or p.role not in BOSSES:
            raise perm.Refused("only an admin unlocks")
        if key not in self.locks:
            raise perm.Refused("not locked")
        lk = self.locks.pop(key)
        self.ledger.emit("setting.changed", p.id, "workspace",
                         data={"key": key, "from": lk["value"], "to": lk["value"], "src": "unlock"})
        self._persist()

    def set(self, key, p, value, desktop=None):
        return self._change(key, p, value, desktop, policy=False)

    def reset(self, key, p, desktop=None):
        s, _where = self._where(key, p, desktop)
        return self.set(key, p, s["default"], desktop)

    def _change(self, key, p, value, desktop, policy):
        s, slot, _admin = self._slot(key, p, desktop)
        lk = self.locks.get(key)
        if lk and not policy:
            # only a workspace Owner or Admin passes a lock, never a desktop admin; a personal
            # setting's lock covers everyone, so it moves only through lock()
            if p.role not in BOSSES or (s["scope"] in PERSONAL and value != lk["value"]):
                raise perm.Refused("locked by an admin")
        owner = s["owner"]
        if owner != "AURORA":
            if owner not in self.writers:
                raise perm.Refused("no writer for %s; refusing to store a copy" % owner)
            self.writers[owner](key, value)   # write first: a failed write changes nothing
        old = self.values.get(slot)
        was = lk["value"] if lk else (old if old is not None else s["default"])
        self.values[slot] = value
        if lk:
            self.locks[key] = {"value": value, "by": p.id}
        self.history.append((slot, old, value, owner))
        self.ledger.emit("setting.changed", p.id, desktop or "workspace",
                         data={"key": key, "from": was, "to": value, "src": "settings"})
        self._persist()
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
