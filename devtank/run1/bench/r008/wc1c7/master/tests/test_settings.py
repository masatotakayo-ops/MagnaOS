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
    a = s.set("me.lang", owner, "en")
    with pytest.raises(perm.Refused):
        s.undo(a, owner)                 # nothing earlier
    b = s.set("me.lang", owner, "ar")
    c = s.set("me.lang", owner, "es")
    with pytest.raises(perm.Refused):
        s.undo(b, owner)                 # changed since
    s.undo(c, owner)
    assert s.values[("me.lang", "olga")] == "ar"

def test_admin_can_change_a_lock_and_only_owner_undoes_personal(ledger, owner, member):
    s, _ = make(ledger)
    s.lock("me.sound", owner, False); s.lock("me.sound", owner, True)
    assert s.locks["me.sound"]["value"] is True
    s2, _ = make(ledger)
    s2.set("me.lang", member, "en"); n = s2.set("me.lang", member, "ar")
    with pytest.raises(perm.Refused):
        s2.undo(n, owner)
    s2.undo(n, member)
    assert s2.values[("me.lang", "mo")] == "en"

# ---- defaults, reset, and the lock record --------------------------------------------------------
import json, os
TYPE_OF = {bool: "toggle", int: "number", float: "number", str: "text"}

def test_every_default_equals_the_mockup_starting_value():
    with open(os.path.join(os.path.dirname(__file__), "..", "tools", "mockup_defaults.json")) as f:
        mock = {x["key"]: x["value"] for x in json.load(f)}
    assert set(mock) == set(CATALOG)
    differ = sorted(k for k, s in CATALOG.items() if "default" not in s or s["default"] != mock[k]
                    or type(s["default"]) is not type(mock[k]))
    assert differ == ["me.email", "me.name"] and CATALOG["me.name"]["default"] == CATALOG["me.email"]["default"] == ""
    assert all("lock" in s and s["lock"] is None for s in CATALOG.values())

def test_get_and_reset_return_the_default(ledger, owner):
    s, calls = make(ledger)
    assert s.get("me.sound", owner) is True
    s.set("me.sound", owner, False)
    s.reset("me.sound", owner)
    assert s.get("me.sound", owner) is True
    s.reset("me.name", owner)
    assert calls[-1] == ("me.name", "")

def test_every_setting_resets_to_its_default(ledger, owner):
    part = Part()
    s = Settings(ledger, {o: part for o in OWNERS})
    for key, spec in CATALOG.items():
        s.reset(key, owner, "plant")
        assert s.get(key, owner, "plant") == spec["default"], key

def test_locked_refuses_a_member_and_an_admin_changes_it(ledger, owner, member):
    s, _ = make(ledger)
    s.lock("me.sound", owner, False)
    with pytest.raises(perm.Refused):
        s.set("me.sound", member, True)
    with pytest.raises(perm.Refused):
        s.reset("me.sound", member)
    assert s.get("me.sound", member) is False
    s.set("me.sound", owner, True)
    assert s.get("me.sound", member) is True
    assert s.schema("me.sound")["lock"] == {"value": True, "by": "olga"}

def test_a_desktop_delegate_cannot_override_a_workspace_lock(ledger, owner):
    s, _ = make(ledger)
    lead = perm.Principal("lea", "Member", desktops=frozenset({"plant"}), admin_of=frozenset({"plant"}))
    s.lock("desk.plant.cloud", owner, "local")
    with pytest.raises(perm.Refused):
        s.set("desk.plant.cloud", lead, "cloud")

def test_lock_record_survives_a_restart(ledger, owner, member):
    s, _ = make(ledger)
    s.lock("me.sound", owner, False)
    s2, _ = make(ledger)
    s2.load(json.loads(json.dumps(s.dump())))
    assert s2.get("me.sound", member) is False and s2.schema("me.sound")["lock"]["by"] == "olga"
    with pytest.raises(perm.Refused):
        s2.set("me.sound", member, True)
    with pytest.raises(perm.Refused):
        s2.load({"values": [], "locks": {"me.nope": {}}})

# ---- value types and read-through ----------------------------------------------------------------
from aurora_contracts.settings import TYPES, Drift, fits
from aurora_contracts.gate import Gate, Held

class Part:
    """A fake owning part. It holds its own values, so it can disagree with AURORA."""
    def __init__(self):
        self.held = {}
    def read(self, key, where):
        return self.held.get((key, where))
    def write(self, key, value, where):
        self.held[(key, where)] = value

WRONG = {"bool": ["on", 1, None], "text": [1, True, None], "choice": ["no such choice", None, []],
         "range": ["5", True, None, -10**9, 10**9], "minutes": [-1, 1440, "09:00", 1.0], "fixed": [False, 0, 1, "on", None]}

def test_every_setting_has_a_type_that_its_default_fits():
    assert set(TYPES) == set(CATALOG)
    assert [k for k, s in CATALOG.items() if not fits(k, s["default"])] == []

def test_a_wrong_typed_value_is_refused_by_set_and_lock_and_nothing_is_written(ledger, owner):
    part = Part()
    s = Settings(ledger, {o: part for o in OWNERS})
    for key, t in TYPES.items():
        for bad in WRONG[t["kind"]]:
            for how in (s.set, s.lock):
                with pytest.raises(perm.Refused):
                    how(key, owner, bad, "plant")
    assert not part.held and not s.values and not ledger.events

def test_range_keeps_to_its_bounds_and_steps():
    assert fits("aur.budget", 10) and fits("aur.budget", 500) and fits("app.inv.tol", 2.5)
    assert not fits("aur.budget", 15) and not fits("aur.budget", 510) and not fits("app.inv.tol", 1.2)

def test_get_answers_from_the_part_not_from_auroras_last_write(ledger, owner, member):
    part = Part()
    s = Settings(ledger, {"Keycloak": part})
    s.set("me.name", owner, "Olga"); s.set("me.name", member, "Mo")
    assert part.held == {("me.name", "olga"): "Olga", ("me.name", "mo"): "Mo"}
    part.held[("me.name", "olga")] = "Changed in Keycloak"
    assert s.get("me.name", owner) == "Changed in Keycloak" and s.get("me.name", member) == "Mo"

def test_get_refuses_rather_than_answer_from_a_copy(ledger, owner):
    s = Settings(ledger, {"Keycloak": lambda k, v: None})
    s.set("me.name", owner, "Olga")
    with pytest.raises(perm.Refused):
        s.get("me.name", owner)
    part = Part()
    with pytest.raises(perm.Refused):
        Settings(ledger, {"Keycloak": part}).get("me.name", owner)    # the part holds nothing
    part.held[("me.name", "olga")] = 7
    with pytest.raises(perm.Refused):
        Settings(ledger, {"Keycloak": part}).get("me.name", owner)    # wrong type from the part

def test_a_part_that_ignores_a_lock_is_reported(ledger, owner):
    part = Part()
    s = Settings(ledger, {"Keycloak": part})
    s.lock("me.passkey", owner, True)
    assert s.get("me.passkey", owner) is True
    part.held[("me.passkey", "olga")] = False
    with pytest.raises(Drift) as d:
        s.get("me.passkey", owner)
    assert (d.value.locked, d.value.actual) == (True, False)

def test_undo_does_not_overwrite_a_change_made_in_the_part(ledger, owner):
    part = Part()
    s = Settings(ledger, {"Keycloak": part})
    s.set("me.name", owner, "a"); n = s.set("me.name", owner, "b")
    part.held[("me.name", "olga")] = "z"
    with pytest.raises(perm.Refused):
        s.undo(n, owner)
    assert part.held[("me.name", "olga")] == "z"

def test_the_safety_gate_cannot_be_turned_off(ledger, owner):
    s = Settings(ledger, {})
    for how in (s.set, s.lock):
        with pytest.raises(perm.Refused):
            how("aur.gate", owner, False)
    s.values[("aur.gate", "workspace")] = False      # tampered or old saved state
    with pytest.raises(perm.Refused):
        s.get("aur.gate", owner)
    with pytest.raises(Held):
        Gate().pass_through(owner, "mail.send", {}, "send", "plant")
