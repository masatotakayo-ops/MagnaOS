import json, pathlib, shutil, re
M = pathlib.Path("master"); R7 = pathlib.Path("../../r007")
def sub(path, old, new, n=1):
    p = M / path; s = p.read_text(); assert old in s, (path, old); p.write_text(s.replace(old, new, n))

# ---- E0040: one catalog, stricter values (no second payloads.json)
b = "tools/build_data.py"
sub(b, '"huddle.start": {"ags": "list", "hid": "str", "ppl": "list"', '"huddle.start": {"ags": "strs", "hid": "str", "ppl": "strs"')
sub(b, '"setup.done": {"airgap": "bool", "done": "list", "path": "str", "skipped": "list", "values": "obj", "workspace": "str", "written": "list"}',
       '"setup.done": {"airgap": "bool", "done": "strs", "path": "str", "skipped": "strs", "values": "obj", "workspace": "str", "written": "int"}')
sub(b, '"workflow.created": {"id": "str", "name": "str", "steps": "list"}', '"workflow.created": {"id": "str", "name": "str", "steps": "strs"}')
sub(b, '"job.created": {"from": "str?", "id": "str", "n": "int?", "wo": "str?"}', '"job.created": {"from": "str?", "id": "str"}')
sub(b, '"reaction.add": {}', '"reaction.add": {"emoji": "str", "id": "str"}')
e = "aurora_contracts/events.py"
sub(e, 'TYPES = {"str": (str,), "int": (int,), "num": (int, float), "bool": (bool,), "list": (list,),\n         "obj": (dict,), "scalar": (str, int, float, bool)}',
       'TYPES = {"str": (str,), "int": (int,), "num": (int, float), "bool": (bool,), "strs": (list,),\n         "obj": (dict,), "scalar": (str, int, float, bool)}\n\ndef _json(value):\n    try:\n        json.dumps(value, allow_nan=False)      # no NaN, no infinity, nothing a client cannot read\n    except (TypeError, ValueError):\n        return False\n    return True')
sub(e, '    return isinstance(value, TYPES[spec])', '    if spec == "strs" and not (isinstance(value, list) and all(isinstance(x, str) for x in value)):\n        return False\n    return isinstance(value, TYPES[spec]) and _json(value)')
sub(e, '        data = data or {}\n        check_payload', '        data = {} if data is None else data\n        if not isinstance(data, dict):\n            raise BadEvent("%s payload is not an object" % event_type)\n        check_payload')
t = "tests/test_events.py"
sub(t, '"list": [], "obj"', '"strs": [], "obj"'); sub(t, '"list": "a", "obj"', '"strs": [1], "obj"')
sub(t, 'assert [k for k, v in CATALOG.items() if not v["required"]] == ["reaction.add"]   # the mockup sends {}',
       'assert [k for k, v in CATALOG.items() if not v["required"]] == []')
p = M / t; s = p.read_text(); p.write_text(s + '''
@pytest.mark.parametrize("data", [[], "", 0, ["id"]])
def test_payload_must_be_an_object(data, ledger):
    with pytest.raises(BadEvent):
        ledger.emit("work.started", "mo", "plant", data=data)

@pytest.mark.parametrize("name,data", [
    ("budget.warn", {"id": "a", "used": float("nan"), "cap": 1}),
    ("budget.warn", {"id": "a", "used": 1, "cap": float("inf")}),
    ("setup.done", {"path": "p", "workspace": "w", "airgap": False, "values": {"x": object()},
                    "done": [], "skipped": [], "written": 1}),
    ("huddle.start", {"where": "w", "hid": "h", "ppl": [1], "ags": [], "src": "s"}),
])
def test_values_a_client_cannot_read_are_refused(name, data, ledger):
    with pytest.raises(BadEvent):
        ledger.emit(name, "a", "plant", data=data)
''')
sub("breaks.py", "]\n", """ ('events', 'aurora_contracts/events.py', 'if spec == "strs" and not', 'if False and not'),
 ('events', 'aurora_contracts/events.py', 'and _json(value)', ''),
 ('events', 'aurora_contracts/events.py', 'if not isinstance(data, dict):', 'if False:'),
]
""")

# ---- E0041 and slot 4: settings
shutil.copy(R7 / "wa292/master/aurora_contracts/data/mockup_defaults.json", M / "aurora_contracts/data/")
shutil.copy(R7 / "wa292/master/tools/extract_defaults.js", M / "tools/")
(M / "tools/defaults.js").unlink(); (M / "tools/mockup_defaults.json").unlink()
s = (M / b).read_text()
a = s.index('md = {x["key"]'); z = s.index('bad = 0')
s = s[:a] + '''md = {x["key"]: x for x in json.load(open(os.path.join(here, "mockup_defaults.json")))}
IDENTITY = ("me.name", "me.email")   # demo person in the mockup; the sign-in part fills these
for d in dump["defs"]:
    r = split[d["key"]]
    m = md[d["key"]]
    owner = "AURORA" if r["verdict"] == "A" else r["held_by"]
    default = "" if d["key"] in IDENTITY else m["get"]
    e = {"key": d["key"], "label": d["label"], "scope": d["scope"], "adminOnly": d["adminOnly"],
         "default": default, "lock": "company" if m["locked"] else None, "type": type(default).__name__,
         "owner": owner, "held": r["verdict"], "mockup_source": d["source"]}
    if m["opts"] and not m["free"]:
        e["options"] = m["opts"]
    if m["type"] == "range":
        e["min"], e["max"] = m["min"], m["max"]
    settings.append(e)
''' + s[z:]
(M / b).write_text(s)

(M / "aurora_contracts/settings.py").write_text('''"""Settings schema: one service, typed values, write-through to the owning part, locks, and undo.

The value in force is the lock, else the set value, else the default (E0041). A setting held by an
adopted part is never copied here: it is read from that part, and a locked one is written back."""
import json, os
from . import permissions as perm

with open(os.path.join(os.path.dirname(__file__), "data", "settings.json")) as f:
    CATALOG = {s["key"]: s for s in json.load(f)}

SCOPES = ("device", "me", "desktop", "workspace")
OWNERS = ("AURORA", "AgentVerse", "Keycloak", "Buzz", "LiveKit", "NOCA", "Tauri", "Freefall", "Skyfall")
PERSONAL = ("me", "device")
BOSSES = ("Owner", "Admin")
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
        if p is None or not p.authenticated:
            raise perm.Refused("not signed in")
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
        admin = p.role in BOSSES or (scope == "desktop" and where in p.admin_of)
        if (s["adminOnly"] or scope in ("workspace", "desktop")) and not admin:
            raise perm.Refused("only an admin changes this")
        if p.kind == "agent":
            raise perm.Refused("an agent asks for a change; a person applies it")
        return s, where

    def set(self, key, p, value, desktop=None):
        return self._change(key, p, value, desktop, policy=False)

    def reset(self, key, p, desktop=None):
        s, _where = self._where(key, p, desktop)
        return self.set(key, p, s["default"], desktop)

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
        value = self.locks.pop(key)["value"]
        self.ledger.emit("setting.changed", p.id, "workspace",
                         data={"key": key, "from": value, "to": value, "src": "unlock"})
        self._persist()

    def _change(self, key, p, value, desktop, policy):
        s, where = self._slot(key, p, desktop)
        check_value(key, value)
        lk = self.locks.get(key)
        if lk and not policy:
            # only a workspace Owner or Admin passes a lock, never a desktop admin; a personal
            # setting's lock covers everyone, so it moves only through lock()
            if p.role not in BOSSES or (s["scope"] in PERSONAL and value != lk["value"]):
                raise perm.Refused("locked by an admin")
        was = lk["value"] if lk else self._held(key, where)
        if s["owner"] == "AURORA":
            self.values[(key, where)] = value
        else:
            self._part(s["owner"]).write(key, where, value)   # a failed write changes nothing
        if lk:
            self.locks[key] = {"value": value, "by": p.id}
        self.history.append((key, where, was, value))
        self._note(p.id, key, where, was, value, "settings")
        self._persist()
        return len(self.history) - 1

    def undo(self, n, p):
        key, where, old, new = self.history[n]
        if CATALOG[key]["scope"] in PERSONAL and (p is None or where != p.id):
            raise perm.Refused("only its owner undoes a personal setting")
        if (self.locks[key]["value"] if key in self.locks else self._held(key, where)) != new:
            raise perm.Refused("changed since; undo the later change first")
        return self.set(key, p, old, where if CATALOG[key]["scope"] == "desktop" else None)
''')

(M / "tests/test_settings.py").write_text('''import json, os
import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.gate import Gate, Held
from aurora_contracts.settings import CATALOG, SCOPES, OWNERS, Settings, check_value

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "aurora_contracts", "data")

class Part:
    """A fake owning part that keeps its own state, so it can disagree with AURORA."""
    def __init__(self, down=False, deaf=False):
        self.held, self.calls, self.down, self.deaf = {}, [], down, deaf
    def read(self, key, where):
        return self.held.get((key, where))
    def write(self, key, where, value):
        if self.down:
            raise OSError("part is down")
        self.calls.append((key, where, value))
        if not self.deaf:
            self.held[(key, where)] = value

def make(ledger, part=None, **kw):
    part = part or Part()
    kw.setdefault("personal", True)
    return Settings(ledger, {o: part for o in OWNERS if o != "AURORA"}, **kw), part

def other(s):
    v = s["default"]
    if "options" in s:
        return next(o for o in s["options"] if o != v)
    if isinstance(v, bool):
        return not v
    if "min" in s:
        return s["min"] if v != s["min"] else s["max"]
    return v + "x" if isinstance(v, str) else v + 1

def part_key():
    return next(k for k, s in sorted(CATALOG.items()) if s["owner"] != "AURORA" and s["scope"] == "me" and s["type"] == "bool")

def test_catalog():
    assert len(CATALOG) == 92
    assert all(s["scope"] in SCOPES and s["owner"] in OWNERS and s["label"] and s["type"] in ("bool", "int", "float", "str")
               for s in CATALOG.values())
    assert all(s["owner"] == "AURORA" for s in CATALOG.values() if s["held"] == "A")
    assert CATALOG["me.name"]["owner"] == "Keycloak"
    assert "me.passkey" in Settings.find("passkey")

def test_every_setting_matches_the_mockup_default_type_choices_and_lock():
    with open(os.path.join(DATA, "mockup_defaults.json")) as f:
        shown = {d["key"]: d for d in json.load(f)}
    assert set(shown) == set(CATALOG)
    for k, s in CATALOG.items():
        m = shown[k]
        want = "" if k in ("me.name", "me.email") else m["get"]
        assert type(s["default"]) is type(want) and s["default"] == want and s["type"] == type(want).__name__, k
        assert s["lock"] == ("company" if m["locked"] else None), k
        assert s.get("options") == (m["opts"] if m["opts"] and not m["free"] else None), k
        assert (s.get("min"), s.get("max")) == ((m["min"], m["max"]) if m["type"] == "range" else (None, None)), k
        check_value(k, s["default"])

@pytest.mark.parametrize("key", sorted(CATALOG))
def test_wrong_typed_value_is_refused(key, ledger, owner):
    s, part = make(ledger)
    wrong = {"bool": "yes", "int": "1", "float": "1.5", "str": 7}[CATALOG[key]["type"]]
    for bad in (wrong, None, []):
        with pytest.raises(perm.Refused):
            s.set(key, owner, bad, "plant")
        with pytest.raises(perm.Refused):
            s.lock(key, owner, bad, "plant")
    assert not part.calls and not s.values and not s.locks and not ledger.events

@pytest.mark.parametrize("key,bad", [("aur.budget", 9), ("aur.budget", 501), ("aur.budget", True),
                                     ("me.mode", "expert"), ("desk.plant.clear", "Open")])
def test_outside_choices_or_range_is_refused(key, bad, ledger, owner):
    with pytest.raises(perm.Refused):
        make(ledger)[0].set(key, owner, bad)

def test_every_setting_sets_and_resets_to_its_default(ledger, owner):
    s, part = make(ledger)
    for k, d in CATALOG.items():
        desk = "plant" if d["scope"] == "desktop" else None
        assert s.get(k, owner, desk) == d["default"], k
        if k == "aur.gate":
            continue
        s.set(k, owner, other(d), desk)
        assert s.get(k, owner, desk) == other(d), k
        s.reset(k, owner, desk)
        assert s.get(k, owner, desk) == d["default"], k

def test_get_reads_the_owning_part_and_keeps_no_copy(ledger, owner, member):
    key = part_key()
    s, part = make(ledger)
    s.set(key, owner, not CATALOG[key]["default"])
    assert not s.values
    part.held[(key, "olga")] = CATALOG[key]["default"]       # changed inside the part
    assert s.get(key, owner) == CATALOG[key]["default"]
    part.held[(key, "olga")] = "garbage"
    with pytest.raises(perm.Refused):
        s.get(key, owner)
    with pytest.raises(perm.Refused):
        Settings(ledger, {}).get(key, owner)

def test_a_locked_part_setting_is_written_back_or_refused(ledger, owner, member):
    key = part_key(); d = CATALOG[key]["default"]
    s, part = make(ledger)
    s.lock(key, owner, d)
    part.held[(key, "mo")] = not d
    assert s.get(key, member) == d and part.held[(key, "mo")] == d
    assert ledger.events[-1]["data"]["src"] == "lock"
    part.held[(key, "mo")] = not d; part.deaf = True
    with pytest.raises(perm.Refused):
        s.get(key, member)

def test_a_failed_write_changes_nothing(ledger, owner):
    s, part = make(ledger, Part(down=True))
    with pytest.raises(OSError):
        s.lock(part_key(), owner, False)
    assert not s.locks and not s.values and not ledger.events

def test_the_safety_gate_cannot_be_turned_off(ledger, owner):
    s, _ = make(ledger)
    for change in (lambda: s.set("aur.gate", owner, False), lambda: s.lock("aur.gate", owner, False),
                   lambda: s.load({"values": [["aur.gate", "workspace", False]], "locks": {}}),
                   lambda: s.load({"values": [], "locks": {"aur.gate": {"value": False, "by": "x"}}})):
        with pytest.raises(perm.Refused):
            change()
    assert s.get("aur.gate", owner) is True
    with pytest.raises(Held):
        Gate().pass_through(owner, "mail.send", {}, "send", "plant")

def test_signed_out_agents_and_members(ledger, owner, member):
    s, _ = make(ledger)
    bot = perm.Principal("bot", "Owner", kind="agent", owner="olga")
    for p, key, v in ((None, "me.sound", True), (member, "sys.airgap", True), (bot, "me.sound", False),
                      (owner, "me.nope", True)):
        with pytest.raises(perm.Refused):
            s.set(key, p, v)

def test_me_scope_is_per_person_and_only_its_owner_undoes(ledger, owner, member):
    s, _ = make(ledger)
    s.set("me.sound", owner, True)
    n = s.set("me.sound", member, False)
    assert s.get("me.sound", owner) is True and s.get("me.sound", member) is False
    with pytest.raises(perm.Refused):
        s.undo(n, owner)
    s.undo(n, member)
    assert s.get("me.sound", member) is True

def test_undo_refuses_when_changed_since(ledger, owner):
    s, _ = make(ledger)
    a = s.set("me.text", owner, "Large")
    s.set("me.text", owner, "Larger")
    with pytest.raises(perm.Refused):
        s.undo(a, owner)

def test_company_starts_with_the_schema_locks_and_one_person_with_none(ledger):
    assert set(make(ledger, personal=False)[0].locks) == {k for k, s in CATALOG.items() if s["lock"]} != set()
    assert make(ledger)[0].locks == {}

def test_who_passes_a_lock(ledger, owner, member):
    s, _ = make(ledger, personal=False)
    lead = perm.Principal("pia", "Member", desktops=frozenset({"plant"}), admin_of=frozenset({"plant"}))
    assert s.get("priv.retention", member) == "2 years"
    for change in (lambda: s.set("priv.retention", member, "Forever"), lambda: s.reset("priv.retention", member),
                   lambda: s.set("desk.plant.cloud", lead, "cloud"), lambda: s.lock("me.sound", member, False)):
        with pytest.raises(perm.Refused):
            change()
    s.set("priv.retention", owner, "1 year")
    assert s.get("priv.retention", member) == "1 year" and s.schema("priv.retention")["lock"]["by"] == "olga"
    s.lock("me.sound", owner, False)
    for who, v in ((member, True), (member, False), (owner, True)):
        with pytest.raises(perm.Refused):
            s.set("me.sound", who, v)
    s.unlock("me.sound", owner)
    s.set("me.sound", member, True)
    s.unlock("desk.plant.cloud", owner)
    s.set("desk.plant.cloud", lead, "cloud")

def test_who_may_unlock_and_read(ledger, owner, member):
    s, _ = make(ledger, personal=False)
    bot = perm.Principal("bot", "Owner", kind="agent", owner="olga")
    out = perm.Principal("olga", "Owner", authenticated=False)
    for p in (member, bot, out, None):
        with pytest.raises(perm.Refused):
            s.unlock("priv.retention", p)
    with pytest.raises(perm.Refused):
        s.lock("priv.retention", bot, "1 year")
    with pytest.raises(perm.Refused):
        s.get("desk.finance.clear", member)
    assert s.get("desk.plant.clear", member) == "Confidential"

def test_locks_survive_a_restart(ledger, owner, member):
    saved = []
    s, _ = make(ledger, save=lambda st: saved.append(json.dumps(st)))
    s.lock("me.sound", owner, False)
    s2, _ = make(ledger, state=json.loads(saved[-1]))
    assert s2.locks == s.locks and s2.values == s.values
    with pytest.raises(perm.Refused):
        s2.set("me.sound", member, True)
    with pytest.raises(perm.Refused):
        s2.load({"values": [], "locks": {"me.nope": {"value": 1}}})
''')

# drift: mockup defaults (E0041)
p = M / "tests/test_drift.py"; s = p.read_text()
w = (R7 / "wa292/master/tests/test_drift.py").read_text(); p.write_text(s + "\n" + w[w.index("def _playwright"):])
s = (M / "breaks.py").read_text()
s = re.sub(r" \('settings', .*\n", "", s)
S = "'aurora_contracts/settings.py'"
brk = [
 ('if p.role not in BOSSES or (s["scope"] in PERSONAL and value != lk["value"]):', 'if False:'),
 ('            self._part(s["owner"]).write(key, where, value)', '            pass'),
 ('if p.kind == "agent":', 'if False:'),
 ('if (s["adminOnly"] or scope in ("workspace", "desktop")) and not admin:', 'if False:'),
 ('!= new:\n            raise', '!= new and False:\n            raise'),
 ('if not isinstance(value, TYPES[s["type"]]) or (isinstance(value, bool) and s["type"] != "bool"):', 'if False:'),
 ('if "options" in s and value not in s["options"]:', 'if False:'),
 ('if "min" in s and not', 'if False and not'),
 ('if key in FIXED and value != FIXED[key]:', 'if False:'),
 ('v = self._part(s["owner"]).read(key, where)', 'v = None'),
 ('if have != want:', 'if False:'),
 ('if part.read(key, where) != want:', 'if False:'),
 ('check_value(k, v)\n', 'pass\n'),
 ('if s["lock"] == "company"}', 'if False}'),
 ('self.locks = {k: dict(v) for k, v in saved["locks"].items()}', 'self.locks = {}'),
 ('if lk:\n            self.locks[key]', 'if False:\n            self.locks[key]'),
 ('return self._held(key, where)\n        want', 'return CATALOG[key]["default"]\n        want'),
]
rows = "".join(" %r,\n" % (("settings", "aurora_contracts/settings.py", a, b),) for a, b in brk)
rows += " %r,\n" % (("settings", "aurora_contracts/data/settings.json", '"key": "me.passkey"', '"key": "me.pass"'),)
(M / "breaks.py").write_text(s.replace("]\n", rows + "]\n", 1) if s.rstrip().endswith("]") else s)
