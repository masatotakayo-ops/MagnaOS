import json, os
import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.settings import CATALOG, SCOPES, OWNERS, Settings
TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")

def make(ledger, fail=False):
    calls = []
    def write(k, v):
        if fail:
            raise OSError("part is down")
        calls.append((k, v))
    return Settings(ledger, {"Keycloak": write}), calls

def test_catalog():
    assert len(CATALOG) == 92
    assert all(s["scope"] in SCOPES and s["owner"] in OWNERS and s["label"] for s in CATALOG.values())
    assert all(s["owner"] == "AURORA" for s in CATALOG.values() if s["held"] == "A")
    assert CATALOG["me.name"]["owner"] == "Keycloak"

def test_find():
    assert "me.passkey" in Settings.find("passkey")

def test_unknown_and_signed_out(ledger, owner):
    s, _ = make(ledger)
    with pytest.raises(perm.Refused):
        s.set("me.nope", owner, 1)
    with pytest.raises(perm.Refused):
        s.set("me.sound", None, 1)

def test_write_through_and_no_shadow_copy(ledger, owner):
    s, calls = make(ledger)
    s.set("me.name", owner, "Olga")
    assert calls == [("me.name", "Olga")]
    assert ledger.events[-1]["type"] == "setting.changed"
    s2 = Settings(ledger, {})
    with pytest.raises(perm.Refused):
        s2.set("me.name", owner, "x")
    s3, _ = make(ledger, fail=True)
    with pytest.raises(OSError):
        s3.set("me.name", owner, "x")
    assert not s3.values

def test_workspace_settings_need_an_admin_and_agents_never_write(ledger, member):
    s, _ = make(ledger)
    with pytest.raises(perm.Refused):
        s.set("sys.airgap", member, True)
    bot = perm.Principal("bot", "Owner", kind="agent", owner="olga")
    with pytest.raises(perm.Refused):
        s.set("me.sound", bot, False)

def test_me_scope_is_per_person(ledger, owner, member):
    s, _ = make(ledger)
    s.set("me.sound", owner, True); s.set("me.sound", member, False)
    assert s.values[("me.sound", "olga")] is True and s.values[("me.sound", "mo")] is False

def test_lock(ledger, owner, member):
    s, _ = make(ledger)
    with pytest.raises(perm.Refused):
        s.lock("me.sound", member, False)
    s.lock("me.sound", owner, False)
    with pytest.raises(perm.Refused):
        s.set("me.sound", member, True)

def test_undo(ledger, owner):
    s, _ = make(ledger)
    a = s.set("me.sound", owner, "a")
    with pytest.raises(perm.Refused):
        s.undo(a, owner)                 # nothing earlier
    b = s.set("me.sound", owner, "b")
    c = s.set("me.sound", owner, "c")
    with pytest.raises(perm.Refused):
        s.undo(b, owner)                 # changed since
    s.undo(c, owner)
    assert s.values[("me.sound", "olga")] == "b"

def test_admin_can_change_a_lock_and_only_owner_undoes_personal(ledger, owner, member):
    s, _ = make(ledger)
    s.lock("me.sound", owner, False); s.lock("me.sound", owner, True)
    assert s.locks["me.sound"]["value"] is True
    s2, _ = make(ledger)
    s2.set("me.sound", member, "a"); n = s2.set("me.sound", member, "b")
    with pytest.raises(perm.Refused):
        s2.undo(n, owner)
    s2.undo(n, member)
    assert s2.values[("me.sound", "mo")] == "a"

def everyone(ledger, **kw):
    calls = []
    writers = {o: lambda k, v: calls.append((k, v)) for o in OWNERS if o != "AURORA"}
    return Settings(ledger, writers, **kw), calls

def other(v):
    return (not v) if isinstance(v, bool) else v + 1 if isinstance(v, (int, float)) else v + "x"

def test_every_setting_has_a_default_from_the_mockup_and_a_lock_field():
    with open(os.path.join(TOOLS, "mockup_defaults.json")) as f:
        shown = {d["key"]: d for d in json.load(f)}
    assert set(shown) == set(CATALOG)
    for k, s in CATALOG.items():
        m = shown[k]
        want = "" if k in ("me.name", "me.email") else m["get"]
        assert type(s["default"]) is type(want) and s["default"] == want, k
        assert s["lock"] == ("company" if m["locked"] else None), k
        if m["type"] == "toggle":
            assert type(s["default"]) is bool, k
        if m["opts"] and not m["free"]:
            assert s["default"] in m["opts"], k
        if m["type"] == "range":
            assert m["min"] <= s["default"] <= m["max"], k

def test_reset_returns_the_default(ledger, owner):
    s, calls = everyone(ledger, personal=True)
    for k, d in CATALOG.items():
        desk = "plant" if d["scope"] == "desktop" else None
        assert s.get(k, owner, desk) == d["default"], k
        s.set(k, owner, other(d["default"]), desk)
        assert s.get(k, owner, desk) == other(d["default"]), k
        s.reset(k, owner, desk)
        assert s.get(k, owner, desk) == d["default"], k
    assert ("me.name", "") in calls

def test_company_starts_with_the_schema_locks_and_one_person_with_none(ledger):
    assert set(everyone(ledger)[0].locks) == {k for k, s in CATALOG.items() if s["lock"]} != set()
    assert everyone(ledger, personal=True)[0].locks == {}

def test_locked_setting_refuses_member_and_takes_admin_change(ledger, owner, member):
    s, _ = everyone(ledger)
    # workspace setting, locked as shipped
    assert s.get("priv.retention", member) == "2 years"
    for change in (lambda: s.set("priv.retention", member, "Forever"), lambda: s.reset("priv.retention", member)):
        with pytest.raises(perm.Refused):
            change()
    s.set("priv.retention", owner, "1 year")
    assert s.get("priv.retention", member) == "1 year" and s.locks["priv.retention"] == {"value": "1 year", "by": "olga"}
    # personal setting: the admin moves the lock with lock(), and it holds for everyone
    s.set("me.sound", member, True)
    s.lock("me.sound", owner, False)
    assert s.get("me.sound", member) is False
    for v in (True, False):
        with pytest.raises(perm.Refused):
            s.set("me.sound", member, v)
    with pytest.raises(perm.Refused):
        s.set("me.sound", owner, True)          # a plain change must not move everyone's lock
    s.lock("me.sound", owner, True)
    assert s.get("me.sound", member) is True
    s.unlock("me.sound", owner)
    s.set("me.sound", member, False)
    assert s.get("me.sound", member) is False

def test_desktop_admin_cannot_pass_a_lock(ledger, owner):
    s, _ = everyone(ledger)
    lead = perm.Principal("pia", "Member", desktops=frozenset({"plant"}), admin_of=frozenset({"plant"}))
    for v in ("cloud", "local"):
        with pytest.raises(perm.Refused):
            s.set("desk.plant.cloud", lead, v)
    s.unlock("desk.plant.cloud", owner)
    s.set("desk.plant.cloud", lead, "cloud")

def test_who_may_unlock_and_read(ledger, owner, member):
    s, _ = everyone(ledger)
    bot = perm.Principal("bot", "Owner", kind="agent", owner="olga")
    out = perm.Principal("olga", "Owner", authenticated=False)
    for p in (member, bot, out, None):
        with pytest.raises(perm.Refused):
            s.unlock("aur.gate", p)
    with pytest.raises(perm.Refused):
        s.lock("aur.gate", bot, False)
    assert s.get("aur.gate", owner) is True
    with pytest.raises(perm.Refused):
        s.get("desk.finance.clear", member)      # member of plant only
    assert s.get("desk.plant.clear", member) == "Confidential"

def test_locks_survive_a_restart_and_a_failed_write_keeps_the_lock(ledger, owner, member):
    saved = []
    s, _ = everyone(ledger, save=lambda st: saved.append(json.dumps(st)))
    s.lock("me.sound", owner, False)
    assert json.loads(saved[-1])["locks"]["me.sound"] == {"value": False, "by": "olga"}
    s.unlock("updates.auto", owner)
    s2, _ = everyone(ledger, state=json.loads(saved[-1]))
    assert s2.locks == s.locks and s2.values == s.values and "updates.auto" not in s2.locks
    with pytest.raises(perm.Refused):
        s2.set("me.sound", member, True)
    def down(k, v):
        raise OSError("part is down")
    s3 = Settings(ledger, {"AgentVerse": down})
    with pytest.raises(OSError):
        s3.lock("me.npush", owner, False)
    assert "me.npush" not in s3.locks

def test_a_saved_lock_for_an_unknown_setting_is_refused(ledger):
    with pytest.raises(perm.Refused):
        everyone(ledger, state={"values": [], "locks": {"me.nope": {}}})

def test_the_change_event_names_the_old_and_the_new_value(ledger, owner):
    s, _ = everyone(ledger, personal=True)
    s.set("me.sound", owner, False)
    assert ledger.events[-1]["data"] == {"key": "me.sound", "from": True, "to": False, "src": "settings"}
