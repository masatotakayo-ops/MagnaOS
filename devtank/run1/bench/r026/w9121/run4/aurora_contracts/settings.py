"""Settings schema: one service, typed values, write-through to the owning part, locks, and undo.

The value in force is the lock, else the set value, else the default (E0041). A setting held by an
adopted part is never copied here: it is read from that part, and a locked one is written back."""
import json, os
from . import permissions as perm

with open(os.path.join(os.path.dirname(__file__), "data", "settings.json")) as f:
    CATALOG = {s["key"]: s for s in json.load(f)}

# AURORA settings the mockup does not show yet, so they are not in the generated settings.json.
ADDED = {"aur.worker_answer": {
    "key": "aur.worker_answer", "label": "Answering a worker's own request", "scope": "workspace",
    "adminOnly": True, "default": "in-scope", "lock": None, "type": "str", "owner": "AURORA", "held": "A",
    "options": ["approvable", "refuse-only", "in-scope"]},
    "sys.model": {
    "key": "sys.model", "label": "Model", "scope": "workspace", "adminOnly": True, "default": "",
    "lock": None, "type": "str", "owner": "AURORA", "held": "A"}}
CATALOG.update(ADDED)

SCOPES = ("device", "me", "desktop", "workspace")
OWNERS = ("AURORA", "AgentVerse", "Keycloak", "Buzz", "LiveKit", "NOCA", "Tauri", "Freefall", "Skyfall")
PERSONAL = ("me", "device")
BOSSES = ("Owner", "Admin")
SOURCES = ("settings", "ask")  # where a person's change came from; history and the ledger keep it
MINUTES = ("me.quietFrom", "me.quietTo")    # minutes after midnight
FIXED = {"aur.gate": True}       # one safety gate: no person, lock, or stored state turns it off
TYPES = {"bool": (bool,), "int": (int,), "float": (int, float), "str": (str,)}

def check_value(key, value):
    """Refuse a value of the wrong type, outside the choices, or outside the range."""
    s = CATALOG.get(key)
    if s is None:
        raise perm.Refused("unknown setting: %s" % key)
    if not isinstance(value, TYPES[s["type"]]) or (isinstance(value, bool) and s["type"] != "bool"):
        raise perm.Refused("%s takes a value of type %s" % (key, s["type"]))
    if "options" in s and value not in s["options"]:
        raise perm.Refused("%s is one of %s" % (key, s["options"]))
    if "min" in s and not s["min"] <= value <= s["max"]:
        raise perm.Refused("%s is between %s and %s" % (key, s["min"], s["max"]))
    if key in MINUTES and not 0 <= value <= 1439:
        raise perm.Refused("%s is a time of day, 0 to 1439 minutes" % key)
    if key in FIXED and value != FIXED[key]:
        raise perm.Refused("the safety gate cannot be turned off")

class Settings:
    def __init__(self, ledger, parts, state=None, save=None, personal=False):
        """parts: owner -> object with read(key, where) (None if never set) and write(key, where, value),
        each using that part's own interface. state: what save() was last given. With no state, a
        company starts with the schema's locks and a one-person workspace starts with none."""
        self.ledger, self.parts, self.save, self.history = ledger, parts, save, []
        self.values, self.locks = {}, {}
        if state is not None:
            self.load(state)
        elif not personal:
            self.locks = {k: {"value": s["default"], "by": "company policy"}
                          for k, s in CATALOG.items() if s["lock"] == "company"}

    def dump(self):
        """Everything AURORA must keep across a restart, as JSON-safe data."""
        return {"values": [[k, w, v] for (k, w), v in sorted(self.values.items())],
                "locks": {k: dict(v) for k, v in self.locks.items()}}

    def load(self, saved):
        for k, v in [(k, v) for k, _w, v in saved["values"]] + [(k, r["value"]) for k, r in saved["locks"].items()]:
            check_value(k, v)
        self.values = {(k, w): v for k, w, v in saved["values"]}
        self.locks = {k: dict(v) for k, v in saved["locks"].items()}

    def _persist(self):
        if self.save:
            self.save(self.dump())

    @staticmethod
    def find(text):
        t = text.lower()
        return sorted(k for k, s in CATALOG.items() if t in k.lower() or t in s["label"].lower())

    def schema(self, key):
        """The catalog entry with its live lock record."""
        return dict(CATALOG[key], lock=self.locks.get(key))

    @staticmethod
    def _where(key, p, desktop):
        s = CATALOG.get(key)
        if s is None:
            raise perm.Refused("unknown setting: %s" % key)
        perm.signed_in(p)
        if s["scope"] == "desktop":
            where = desktop or (key.split(".")[1] if key.startswith("desk.") else "")
            if not where:
                raise perm.Refused("name the desktop")
        else:
            where = p.id if s["scope"] in PERSONAL else "workspace"
        return s, where

    def _part(self, owner):
        if owner not in self.parts:
            raise perm.Refused("no connection to %s; refusing to store a copy" % owner)
        return self.parts[owner]

    def _held(self, key, where):
        """What is set for this slot: asked of the owning part, or AURORA's own record."""
        s = CATALOG[key]
        if s["owner"] == "AURORA":
            return self.values.get((key, where), s["default"])
        v = self._part(s["owner"]).read(key, where)
        if v is None:
            return s["default"]
        check_value(key, v)
        return v

    def get(self, key, p, desktop=None):
        """The value in force."""
        s, where = self._where(key, p, desktop)
        if s["scope"] == "desktop" and p.role not in BOSSES and where not in p.desktops | p.admin_of:
            raise perm.Refused("not your desktop")
        if key not in self.locks:
            return self._held(key, where)
        want = self.locks[key]["value"]
        if s["owner"] != "AURORA":
            part = self._part(s["owner"])
            have = part.read(key, where)
            if have != want:                       # the part moved on its own: put the lock back
                part.write(key, where, want)
                if part.read(key, where) != want:
                    raise perm.Refused("%s does not hold the locked value of %s" % (s["owner"], key))
                self._note("aurora", key, where, have, want, "lock")
        return want

    def _note(self, actor, key, where, was, value, src):
        desk = where if CATALOG[key]["scope"] == "desktop" else "workspace"
        self.ledger.emit("setting.changed", actor, desk,
                         data={"key": key, "from": was, "to": value, "src": src})

    def _slot(self, key, p, desktop):
        s, where = self._where(key, p, desktop)
        scope = s["scope"]
        admin = p.role in BOSSES or (scope == "desktop" and perm.delegated(p, where))
        if (s["adminOnly"] or scope in ("workspace", "desktop")) and not admin:
            raise perm.Refused("only an admin changes this")
        if p.kind == "agent":
            raise perm.Refused("an agent asks for a change; a person applies it")
        return s, where

    def set(self, key, p, value, desktop=None, src="settings"):
        return self._change(key, p, value, desktop, policy=False, src=src)

    def reset(self, key, p, desktop=None):
        s, _where = self._where(key, p, desktop)
        return self.set(key, p, s["default"], desktop)

    def lock(self, key, p, value, desktop=None):
        if p is None or p.role not in BOSSES:
            raise perm.Refused("only an admin locks")
        n = self._change(key, p, value, desktop, policy=True, src="settings")
        self.locks[key] = {"value": value, "by": p.id}
        self._persist()
        return n

    def unlock(self, key, p):
        if p is None or not p.authenticated or p.kind != "person" or p.role not in BOSSES:
            raise perm.Refused("only an admin unlocks")
        if key not in self.locks:
            raise perm.Refused("not locked")
        value = self.locks.pop(key)["value"]
        self.ledger.emit("setting.changed", p.id, "workspace",
                         data={"key": key, "from": value, "to": value, "src": "unlock"})
        self._persist()

    def admit(self, key, p, value, desktop=None, src="settings", policy=False):
        """Every refusal a change can meet before anything is written."""
        if src not in SOURCES:
            raise perm.Refused("unknown source: %s" % src)
        s, where = self._slot(key, p, desktop)
        check_value(key, value)
        lk = self.locks.get(key)
        if lk and not policy:
            # only a workspace Owner or Admin passes a lock, never a desktop admin; a personal
            # setting's lock covers everyone, so it moves only through lock()
            if p.role not in BOSSES or (s["scope"] in PERSONAL and value != lk["value"]):
                raise perm.Refused("locked by an admin")
        return s, where, lk

    def _change(self, key, p, value, desktop, policy, src):
        s, where, lk = self.admit(key, p, value, desktop, src, policy)
        was = lk["value"] if lk else self._held(key, where)
        if s["owner"] == "AURORA":
            self.values[(key, where)] = value
        else:
            self._part(s["owner"]).write(key, where, value)   # a failed write changes nothing
        if lk:
            self.locks[key] = {"value": value, "by": p.id}
        self.history.append((key, where, was, value, src))
        self._note(p.id, key, where, was, value, src)
        self._persist()
        return len(self.history) - 1

    def undoable(self, n, p, src="settings"):
        """Refuse now what undo(n) would refuse; else (key, old value, desktop)."""
        key, where, old, new, _src = self.history[n]
        if CATALOG[key]["scope"] in PERSONAL and (p is None or where != p.id):
            raise perm.Refused("only its owner undoes a personal setting")
        if (self.locks[key]["value"] if key in self.locks else self._held(key, where)) != new:
            raise perm.Refused("changed since; undo the later change first")
        desk = where if CATALOG[key]["scope"] == "desktop" else None
        self.admit(key, p, old, desk, src)
        return key, old, desk

    def undo(self, n, p, src="settings"):
        key, old, desk = self.undoable(n, p, src)
        return self.set(key, p, old, desk, src=src)
