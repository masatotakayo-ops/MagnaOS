import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.settings import CATALOG, SCOPES, OWNERS, Settings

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

import json, os
MOCK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "mockup_defaults.json")

def test_every_setting_has_a_default_that_matches_the_mockup():
    with open(MOCK) as f:
        mock = {r["key"]: r for r in json.load(f)}
    assert set(mock) == set(CATALOG)
    for k, s in CATALOG.items():
        assert "default" in s and "lock" in s and s["lock"] is None, k
        m, d = mock[k], s["default"]
        if k in ("me.name", "me.email"):
            assert d is None, k
            continue
        assert d is not None and type(d) is type(m["shown"]) and d == m["shown"], k
        if m["type"] == "toggle":
            assert type(d) is bool, k
        if m["type"] == "select" and not m["free"]:
            assert d in m["options"], k
        if m["type"] == "range":
            assert m["min"] <= d <= m["max"], k

def test_reset_returns_the_default(ledger, owner, member):
    s, calls = make(ledger)
    assert s.get("aur.maxag", owner) == 12
    s.set("aur.maxag", owner, 3); s.set("aur.maxag", member, 5)
    assert s.reset("aur.maxag", owner) == 12
    assert s.get("aur.maxag", owner) == 12 and s.get("aur.maxag", member) == 5
    assert ledger.events[-1]["type"] == "setting.changed"
    s.set("me.passkey", owner, False)
    assert s.reset("me.passkey", owner) is True and calls[-1] == ("me.passkey", True)
    for key in ("me.name", "me.nope"):
        with pytest.raises(perm.Refused):
            s.reset(key, owner)

def test_locked_setting_refuses_a_member_and_takes_an_admin_change(ledger, owner, member):
    s, _ = make(ledger)
    s.set("aur.maxag", member, 5)
    s.lock("aur.maxag", owner, 4)
    assert s.get("aur.maxag", member) == 4
    for attempt in (lambda: s.set("aur.maxag", member, 9), lambda: s.set("aur.maxag", member, 4),
                    lambda: s.reset("aur.maxag", member)):
        with pytest.raises(perm.Refused):
            attempt()
    s.set("aur.maxag", perm.Principal("ada", "Admin"), 7)
    assert s.locks["aur.maxag"] == {"value": 7, "by": "ada"}
    assert s.get("aur.maxag", member) == 7
    with pytest.raises(perm.Refused):
        s.set("aur.maxag", member, 9)
    assert s.reset("aur.maxag", owner) == 12 and s.get("aur.maxag", member) == 12

def test_lock_survives_a_restart(ledger, owner, member):
    s, _ = make(ledger)
    s.lock("me.sound", owner, False)
    s2 = Settings(ledger, {}, locks=json.loads(json.dumps(s.lock_state())))
    assert s2.get("me.sound", member) is False
    with pytest.raises(perm.Refused):
        s2.set("me.sound", member, True)
    for bad in ({"me.nope": {"value": 1, "by": "x"}}, {"me.sound": {"value": 1}}):
        with pytest.raises(perm.Refused):
            Settings(ledger, {}, locks=bad)

def test_failed_write_keeps_the_old_lock(ledger, owner):
    s, _ = make(ledger, fail=True)
    s.locks["me.passkey"] = {"value": True, "by": "ada"}
    for attempt in (s.set, s.lock):
        with pytest.raises(OSError):
            attempt("me.passkey", owner, False)
    assert s.locks["me.passkey"] == {"value": True, "by": "ada"} and not s.values
