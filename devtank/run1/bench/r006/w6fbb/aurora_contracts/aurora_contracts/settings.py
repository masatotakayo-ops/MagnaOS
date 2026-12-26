"""Settings schema: one service holds every setting, writes through to the owning part,
records each change so it can be undone, and honours admin locks."""
from dataclasses import dataclass
from .permissions import ROLES, role_on, Denied

SCOPES = ("device", "me", "desktop", "workspace")
OWNERS = ("aurora", "agentverse", "noca", "openshell", "freefall", "skyfall", "hover",
          "buzz", "livekit", "keycloak", "tauri", "app")
MIN_ROLE = {"device": "guest", "me": "guest", "desktop": "admin", "workspace": "admin"}

@dataclass(frozen=True)
class Setting:
    key: str
    label: str
    type: type
    default: object
    scope: str
    owner: str                  # the part that holds the value
    secret: bool = False
    choices: tuple = ()

    def __post_init__(self):
        if self.scope not in SCOPES or self.owner not in OWNERS:
            raise ValueError("bad scope or owner for " + self.key)
        self.validate(self.default)

    def validate(self, value):
        if type(value) is not self.type or (self.choices and value not in self.choices):
            raise ValueError("bad value for " + self.key)

class SettingsService:
    def __init__(self, schema, writers, record):
        """writers: owner -> write(key, target, value) using that part's own interface.
        record(entry): the Ledger."""
        keys = [s.key for s in schema]
        if len(set(keys)) != len(keys):
            raise ValueError("duplicate setting key")
        self.schema = {s.key: s for s in schema}
        self.writers, self.record = writers, record
        self.values, self.locks, self.history = {}, set(), []

    def _target(self, s, actor, desktop, target):
        need = MIN_ROLE[s.scope]
        have = role_on(actor, desktop if s.scope == "desktop" else "*") if s.scope != "me" else \
            max((ROLES[r] for r in actor.roles.values()), default=None)
        if have is None or have < ROLES[need]:
            raise Denied("role too low for " + s.key)
        if s.scope == "me":
            return actor.id
        if s.scope == "desktop":
            return desktop
        return target if s.scope == "device" else "*"

    def get(self, key, target):
        s = self.schema[key]
        value = self.values.get((key, target), s.default)
        return "********" if s.secret else value

    def set(self, actor, key, value, desktop="*", target="this"):
        s = self.schema[key]        # unknown key raises
        s.validate(value)
        where = self._target(s, actor, desktop, target)
        if key in self.locks and (role_on(actor, "*") or 0) < ROLES["admin"]:
            raise Denied(key + " is locked")
        old = self.values.get((key, where), s.default)
        if s.owner != "aurora":
            self.writers[s.owner](key, where, value)    # if this raises, nothing is stored
        self.values[(key, where)] = value
        entry = {"key": key, "target": where, "by": actor.id,
                 "old": None if s.secret else old, "new": None if s.secret else value, "secret": s.secret}
        self.history.append(entry)
        self.record(entry)
        return entry

    def lock(self, actor, key):
        if (role_on(actor, "*") or 0) < ROLES["admin"]:
            raise Denied("only an admin locks")
        self.locks.add(self.schema[key].key)

    def undo(self, actor, entry, desktop="*"):
        if entry["secret"]:
            raise Denied("a secret change cannot be undone, set it again")
        return self.set(actor, entry["key"], entry["old"], desktop=desktop, target=entry["target"])

    def search(self, words):
        w = words.lower()
        return sorted(k for k, s in self.schema.items() if w in k.lower() or w in s.label.lower())
