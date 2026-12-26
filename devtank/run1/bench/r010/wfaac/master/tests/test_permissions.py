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


# ---- every role, people and agents. The expected tables are written out, not derived from the code. ----
E = "read write send delete pay access credential outside_write".split()
ALL, NO_ACCESS = set(E), set(E) - {"access"}
MAY = {("Owner", "person"): ALL, ("Admin", "person"): ALL, ("Member", "person"): NO_ACCESS,
       ("Viewer", "person"): {"read"}, ("Guest", "person"): {"read", "write"},
       ("Owner", "agent"): set(), ("Admin", "agent"): set(), ("Member", "agent"): NO_ACCESS,
       ("Viewer", "agent"): {"read"}, ("Guest", "agent"): {"read", "write"}}
SOON = 4e9

def who(role, kind="person", **k):
    k.setdefault("desktops", PLANT)
    if role == "Guest":
        k.setdefault("expires", SOON)
    return P("u", role, kind=kind, owner="mo" if kind == "agent" else "", **k)

def ok(f, *a, **k):
    try:
        f(*a, **k)
        return True
    except perm.Refused:
        return False

@pytest.mark.parametrize("role,kind", sorted(MAY))
def test_role_effect_desktop_table(role, kind):
    p = who(role, kind)
    assert {e for e in E if ok(perm.check, p, e, "plant")} == MAY[role, kind]
    elsewhere = MAY[role, kind] if role == "Owner" else set()
    assert {e for e in E if ok(perm.check, p, e, "finance")} == elsewhere

@pytest.mark.parametrize("role,extra", [("Member", {"access"}), ("Viewer", set()), ("Guest", set())])
def test_delegated_admin_never_lifts_a_viewer_or_guest(role, extra):
    p = who(role, admin_of=PLANT)
    assert {e for e in E if ok(perm.check, p, e, "plant")} == MAY[role, "person"] | extra
    assert perm.may_approve(p, "someone", "send", "plant") == (role == "Member")

def test_who_may_approve_table():
    for role, kind in MAY:
        got = perm.may_approve(who(role, kind), "u", "send", "plant")
        assert got == (kind == "person" and role in ("Owner", "Admin", "Member")), (role, kind)

def test_unknown_kind_or_bad_label_is_refused_not_crashed():
    assert not ok(perm.check, who("Member", "Agent"), "read", "plant")
    for bad in ("secret", "Personnel: open", ": confidential", None, 3):
        assert not ok(perm.check, who("Member"), "read", "plant", data_class=bad)
    assert not ok(perm.check, who("Member", clearance="Personnel: restricted"), "read", "plant", data_class="internal")

def test_an_ended_guest_is_refused_with_no_clock_passed():
    assert not ok(perm.check, who("Guest", expires=1.0), "read", "plant")

PER, AUDIT = "Personnel: confidential", "Audit: confidential"

def test_areas_do_not_open_each_other():
    nora = who("Member", clearance="restricted", grants=frozenset({PER}))
    assert ok(perm.check, nora, "read", "plant", data_class=PER)
    assert not ok(perm.check, nora, "read", "plant", data_class=AUDIT)
    both = perm.classify_output(["open", PER, AUDIT])
    assert both == (AUDIT, PER)
    cleared_both = who("Member", grants=frozenset({PER, AUDIT}))
    assert ok(perm.check, cleared_both, "read", "plant", data_class=both)
    for target in ("open", PER, AUDIT, "restricted"):
        assert not ok(perm.check, cleared_both, "write", "plant", data_class=both, target_class=target), target
    assert perm.classify_output(["internal", PER]) == PER

def test_what_an_agent_is_cleared_for_taints_what_it_writes():
    bot = who("Member", "agent", grants=frozenset({PER}))
    assert ok(perm.check, bot, "write", "plant", target_class=PER)
    for target in ("open", "internal", AUDIT, "confidential"):
        assert not ok(perm.check, bot, "write", "plant", target_class=target), target
    high = who("Member", "agent", clearance="confidential")
    assert not ok(perm.check, high, "write", "plant", target_class="open")

def test_a_guest_is_never_cleared_for_anything_classified():
    g = who("Guest", clearance="restricted", grants=frozenset({PER}))
    for c in ("internal", "confidential", PER):
        assert not ok(perm.check, g, "read", "plant", data_class=c), c
    assert ok(perm.check, g, "read", "plant")

def test_reading_a_place_needs_its_label():
    assert not ok(perm.check, who("Member"), "read", "plant", target_class=PER)
    assert ok(perm.check, who("Member", grants=frozenset({PER})), "read", "plant", target_class=PER)

def test_entering_a_place():
    open_place, private = perm.Place("plant"), perm.Place("plant", private=True)
    invited = perm.Place("plant", members=frozenset({"u"}))
    assert ok(perm.enter, who("Member"), "plant", open_place)
    assert not ok(perm.enter, who("Member"), "plant", None)
    assert not ok(perm.enter, who("Member"), "plant", perm.Place("finance"))
    assert not ok(perm.enter, who("Owner"), "plant", private)
    assert not ok(perm.enter, who("Guest"), "plant", open_place)
    assert ok(perm.enter, who("Guest"), "plant", invited)

def test_approver_needs_clearance_for_sources_and_agent_taint():
    bot = who("Member", "agent", clearance="confidential")
    for asker, kw in ((who("Member", clearance="confidential"), {"data_class": "confidential"}), (bot, {})):
        g = Gate()
        with pytest.raises(Held) as h:
            g.pass_through(asker, "mail.send", {}, "send", "plant", **kw)
        with pytest.raises(perm.Refused):
            g.approve(h.value.item["id"], perm.Principal("boss", "Owner"))
        g.approve(h.value.item["id"], perm.Principal("boss", "Owner", clearance="confidential"))

def test_approval_does_not_carry_to_a_higher_label():
    g, asker = Gate(), who("Member", clearance="confidential")
    with pytest.raises(Held) as h:
        g.pass_through(asker, "mail.send", {}, "send", "plant")
    token = g.approve(h.value.item["id"], perm.Principal("boss", "Owner"))
    with pytest.raises(perm.Refused):
        g.pass_through(asker, "mail.send", {}, "send", "plant", approval=token, data_class="confidential")
