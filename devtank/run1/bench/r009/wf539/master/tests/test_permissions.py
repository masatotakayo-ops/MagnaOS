import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.gate import Gate, Held, ALLOW, HOLD, BLOCK
P = perm.Principal
PLANT = frozenset({"plant"})

def refused(*a, **k):
    with pytest.raises(perm.Refused):
        perm.check(*a, **k)

def test_deny_by_default(member):
    refused(None, "read", "plant")
    refused(P("x", "Owner", authenticated=False), "read", "plant")
    refused(P("x", "Robot", desktops=PLANT), "read", "plant")
    refused(member, "launch", "plant")
    perm.check(member, "read", "plant")

def test_desktop_boundary(member):
    refused(member, "read", "finance")

def test_roles(member):
    refused(P("v", "Viewer", desktops=PLANT), "write", "plant")
    refused(member, "access", "plant")
    perm.check(P("d", "Member", desktops=PLANT, admin_of=PLANT), "access", "plant")
    refused(P("d", "Member", desktops=PLANT | {"finance"}, admin_of=PLANT), "access", "finance")

def test_guest_has_an_end_date():
    refused(P("g", "Guest", desktops=PLANT), "read", "plant", now=1)
    g = P("g", "Guest", desktops=PLANT, expires=100)
    perm.check(g, "read", "plant", now=99)
    refused(g, "read", "plant", now=100)
    refused(g, "send", "plant", now=1)

def test_agent_needs_owner():
    refused(P("a", "Member", kind="agent", desktops=PLANT), "read", "plant")
    perm.check(P("a", "Member", kind="agent", owner="mo", desktops=PLANT), "read", "plant")

def test_classification_follows_data(member):
    assert perm.classify_output(["open", "confidential", "internal"]) == "confidential"
    refused(member, "read", "plant", data_class="confidential")
    cleared = P("c", "Member", desktops=PLANT, clearance="confidential")
    refused(cleared, "write", "plant", data_class="confidential", target_class="open")
    perm.check(cleared, "write", "plant", data_class="confidential", target_class="confidential")

def test_who_may_approve(member, owner):
    agent = P("a", "Owner", kind="agent", owner="olga")
    assert perm.may_approve(owner, "a", "pay", "plant")
    assert not perm.may_approve(agent, "a", "send", "plant")
    assert not perm.may_approve(P("v", "Viewer", desktops=PLANT), "v", "send", "plant")
    assert not perm.may_approve(P("ad", "Admin", desktops=frozenset({"finance"})), "mo", "send", "plant")
    assert perm.may_approve(member, "mo", "send", "plant")
    assert not perm.may_approve(member, "someone", "send", "plant")
    assert not perm.may_approve(member, "mo", "access", "plant")

@pytest.mark.parametrize("effect", ["send", "delete", "pay", "access", "credential", "outside_write"])
def test_effects_are_held(effect):
    assert Gate().verdict(effect) == HOLD

def test_rules_may_relax_send_but_never_money_access_or_credentials():
    assert Gate(relaxed={"send"}).verdict("send") == ALLOW
    for e in ("pay", "access", "credential"):
        with pytest.raises(ValueError):
            Gate(relaxed={e})

def test_outside_opinion_only_tightens():
    g = Gate()
    assert g.verdict("send", ALLOW) == HOLD
    assert g.verdict("read", HOLD) == HOLD
    assert g.verdict("read", "nonsense") == BLOCK

def test_approval_is_single_use_and_bound_to_the_action(owner, member):
    g = Gate()
    def go(args, who=member, approval=None):
        g.pass_through(who, "mail.send", args, "send", "plant", approval=approval)
    with pytest.raises(Held) as h:
        go({"to": "a"})
    token = g.approve(h.value.item["id"], owner)
    with pytest.raises(perm.Refused):
        go({"to": "evil"}, approval=token)
    with pytest.raises(perm.Refused):
        go({"to": "a"}, approval=token)        # a mismatch burns the token
    with pytest.raises(Held) as h:
        go({"to": "a"})
    token = g.approve(h.value.item["id"], owner)
    go({"to": "a"}, approval=token)
    with pytest.raises(perm.Refused):
        go({"to": "a"}, approval=token)

def test_agent_cannot_approve_its_own_hold():
    g = Gate()
    bot = P("bot", "Member", kind="agent", owner="mo", desktops=PLANT)
    with pytest.raises(Held) as h:
        g.pass_through(bot, "mail.send", {}, "send", "plant")
    with pytest.raises(perm.Refused):
        g.approve(h.value.item["id"], bot)

def test_member_approves_their_own_agents_hold(member):
    g = Gate()
    bot = P("bot", "Member", kind="agent", owner="mo", desktops=PLANT)
    with pytest.raises(Held) as h:
        g.pass_through(bot, "mail.send", {}, "send", "plant")
    g.pass_through(bot, "mail.send", {}, "send", "plant", approval=g.approve(h.value.item["id"], member))

def test_an_adapters_item_cannot_be_used_up_by_a_bare_approve(g, owner):
    item = g.hold(owner, "noca.respond", {}, "outside_write", "plant", via="noca")
    with pytest.raises(perm.Refused):
        g.approve(item["id"], owner)
    assert item["id"] in g.pending
