import json, os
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

# --- every role, person and agent, against each scope. Written by hand. ---
ROLE_NAMES = ("Owner", "Admin", "Member", "Viewer", "Guest")
BOOL_ME = "me.quiet"
BOOL_WS = next(k for k, s in sorted(CATALOG.items())
               if s["scope"] == "workspace" and s["type"] == "bool" and s["owner"] == "AURORA" and k != "aur.gate")

def person(role, kind="person", **kw):
    kw.setdefault("desktops", frozenset({"plant"}))
    kw.setdefault("expires", 4e9 if role == "Guest" else 0.0)
    return perm.Principal("u", role, kind=kind, owner="mo" if kind == "agent" else "", **kw)

def changes(ledger, who, key, lock=False):
    s, _part = make(ledger)
    value = other(CATALOG[key])
    try:
        (s.lock if lock else s.set)(key, who, value)
    except perm.Refused:
        assert s.values == {} and s.locks == {}
        return False
    assert s.get(key, perm.Principal("u", "Owner")) == value
    return True

@pytest.mark.parametrize("role", ROLE_NAMES)
def test_who_changes_a_setting(ledger, role):
    boss = role in ("Owner", "Admin")
    p = person(role)
    assert changes(ledger, p, BOOL_WS) == boss
    assert changes(ledger, p, BOOL_WS, lock=True) == boss
    assert changes(ledger, p, "desk.plant.cloud") == boss
    assert changes(ledger, p, BOOL_ME)
    lead = person(role, admin_of=frozenset({"plant"}))
    assert changes(ledger, lead, "desk.plant.cloud") == (role in ("Owner", "Admin", "Member"))
    assert changes(ledger, lead, BOOL_WS) == boss
    bot = person(role, "agent", admin_of=frozenset({"plant"}))
    assert not any(changes(ledger, bot, k) for k in (BOOL_ME, BOOL_WS, "desk.plant.cloud"))

def test_an_ended_guest_changes_and_reads_nothing(ledger):
    ended = person("Guest", expires=1.0)
    assert not changes(ledger, ended, BOOL_ME)
    s, _part = make(ledger)
    with pytest.raises(perm.Refused):
        s.get(BOOL_ME, ended)
