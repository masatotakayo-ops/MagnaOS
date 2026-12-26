import dataclasses, pytest
from helpers import *
from aurora_contracts.permissions import role_on, cleared, can, derived_class, Denied, ROLES

def test_deny_by_default_and_desktop_scope():
    assert not can(MEMBER, "finance", "viewer")
    assert not can(GUEST, "plant", "viewer")
    assert can(OWNER, "finance", "admin")

def test_agent_never_exceeds_owner():
    assert role_on(AGENT, "plant") == ROLES["member"]
    assert not cleared(AGENT, "confidential")
    assert role_on(Actor("x", "agent", {"*": "owner"}), "plant") is None

def test_classification_follows_data():
    assert derived_class(["public", "confidential", "internal"]) == "confidential"

def ticket(g, effects=("write",), answers=SAFE, hints=(), actor=MEMBER, args={"a": 1}):
    return g.check(actor, "plant", "c", "op", args, effects, answers, hints)

def test_verdicts():
    g = Gate()
    assert ticket(g).verdict == "allow"
    for e in ("send", "delete", "pay", "access", "credential", "write_outside"):
        assert ticket(g, [e]).verdict == "hold", e
    assert ticket(g, []).verdict == "block"
    assert ticket(g, ["fly"]).verdict == "block"
    assert ticket(g, actor=VIEWER).verdict == "block"
    assert ticket(g, answers=dict(SAFE, injected_instruction=False)).verdict == "block"
    assert ticket(g, answers=dict(SAFE, right_target=False)).verdict == "hold"
    assert ticket(g, answers={k: v for k, v in SAFE.items() if k != "previous_step_ok"}).verdict == "hold"

def test_written_rule_lifts_only_its_own_hold():
    g = Gate(allow_rules={("c", "op")})
    assert ticket(g, ["send"]).verdict == "allow"
    assert g.check(MEMBER, "plant", "c", "other", {}, ["send"], SAFE).verdict == "hold"
    assert ticket(g, ["send"], answers=dict(SAFE, right_target=False)).verdict == "hold"

def test_screener_only_tightens():
    g = Gate()
    assert ticket(g, ["send"], hints=["allow"]).verdict == "hold"
    assert ticket(g, hints=["block"]).verdict == "block"
    assert ticket(g, hints=["maybe"]).verdict == "hold"

def test_permit_is_bound_and_single_use():
    g = Gate()
    t = ticket(g)
    for bad in [(ADMIN, "plant", "c", "op", {"a": 1}), (MEMBER, "finance", "c", "op", {"a": 1}),
                (MEMBER, "plant", "c", "other", {"a": 1}), (MEMBER, "plant", "c", "op", {"a": 2})]:
        with pytest.raises(Denied):
            g.redeem(t, *bad)
    with pytest.raises(Denied):
        g.redeem(dataclasses.replace(t), MEMBER, "plant", "c", "op", {"a": 1})
    g.redeem(t, MEMBER, "plant", "c", "op", {"a": 1})
    with pytest.raises(Denied):
        g.redeem(t, MEMBER, "plant", "c", "op", {"a": 1})

def test_only_a_person_releases_a_hold():
    g = Gate()
    t = ticket(g, ["send"])
    with pytest.raises(Denied):
        g.redeem(t, MEMBER, "plant", "c", "op", {"a": 1})
    for who in (AGENT, VIEWER):
        with pytest.raises(Denied):
            g.approve(t, who)
    g.approve(t, ADMIN)
    g.redeem(t, MEMBER, "plant", "c", "op", {"a": 1})
    with pytest.raises(Denied):
        g.approve(ticket(g, answers=dict(SAFE, injected_instruction=False)), OWNER)
