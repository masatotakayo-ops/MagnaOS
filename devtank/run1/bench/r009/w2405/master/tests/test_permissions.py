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

# --- every role, person and agent. The tables are written by hand, not read from the model. ---
EVERY = ("read", "write", "send", "delete", "pay", "access", "credential", "outside_write")
MAY = {
    "Owner": EVERY,
    "Admin": EVERY,
    "Member": ("read", "write", "send", "delete", "pay", "credential", "outside_write"),
    "Viewer": ("read",),
    "Guest": ("read", "write"),
}
KINDS = ("person", "agent")

def who(role, kind="person", **kw):
    kw.setdefault("desktops", PLANT)
    if role == "Guest":
        kw.setdefault("expires", 4e9)
    if kind == "agent":
        kw.setdefault("owner", "mo")
    return P("u", role, kind=kind, **kw)

def allowed(*a, **k):
    try:
        perm.check(*a, **k)
        return True
    except perm.Refused:
        return False

@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("role", list(MAY))
def test_role_by_effect(role, kind):
    assert tuple(e for e in EVERY if allowed(who(role, kind), e, "plant")) == MAY[role]
    assert not any(allowed(who(role, kind), e, "finance") for e in EVERY) or role == "Owner"

@pytest.mark.parametrize("role", list(MAY))
def test_only_owner_admin_or_member_can_be_a_delegated_admin(role):
    p = who(role, admin_of=PLANT)
    assert allowed(p, "access", "plant") == (role in ("Owner", "Admin", "Member"))
    assert allowed(who(role, desktops=frozenset(), admin_of=PLANT), "read", "plant") == (role in ("Owner", "Admin", "Member"))
    assert perm.may_approve(p, "someone", "pay", "plant") == (role in ("Owner", "Admin", "Member"))

@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("role", list(MAY))
def test_role_by_approval(role, kind):
    p = who(role, kind)
    others = tuple(e for e in EVERY if perm.may_approve(p, "someone", e, "plant"))
    own = tuple(e for e in EVERY if perm.may_approve(p, "u", e, "plant"))
    if kind == "agent":
        assert others == own == ()
    elif role in ("Owner", "Admin"):
        assert others == own == EVERY
    else:
        assert others == ()
        assert own == (MAY["Member"] if role == "Member" else ())

def test_ended_or_unsigned_principals_do_nothing_without_a_clock():
    ended = who("Guest", expires=1.0)
    assert not allowed(ended, "read", "plant")
    assert not perm.may_approve(P("o", "Owner", authenticated=False), "o", "send", "plant")
    assert not perm.may_approve(P("a", "Admin", desktops=PLANT, kind="robot"), "o", "send", "plant")

OPEN = perm.Group("lobby", "plant", "open")
SECRET = perm.Group("board", "plant", "confidential")
PRIVATE = perm.Group("hr", "plant", "internal", True, frozenset({"u"}))

def enter(p, effect, group, sources=(), desktop="plant"):
    try:
        perm.check_group(p, effect, group, desktop, None if sources is None else list(sources))
        return True
    except perm.Refused:
        return False

def test_a_guest_never_reads_a_classified_group():
    for cls in ("confidential", "restricted"):
        invited = perm.Group("g", "plant", cls, True, frozenset({"u"}))
        assert not enter(who("Guest"), "read", invited)
    assert not enter(who("Guest"), "read", SECRET)
    assert not enter(who("Guest"), "read", OPEN), "a guest sees only what they were invited to"
    assert enter(who("Guest"), "read", perm.Group("g", "plant", "open", False, frozenset({"u"})))

@pytest.mark.parametrize("role", list(MAY))
def test_group_entry_by_role(role):
    agent = who(role, "agent")
    assert enter(who(role), "read", SECRET) is False           # no clearance above internal by default
    assert enter(who(role, clearance="confidential"), "read", SECRET) == (role != "Guest")
    assert enter(agent, "read", OPEN) == (role != "Guest")
    assert enter(who(role), "read", PRIVATE)
    assert not enter(P("x", role, desktops=PLANT, expires=4e9, clearance="restricted"), "read", PRIVATE)

def test_an_agent_never_writes_confidential_into_an_open_group():
    for clearance in perm.CLASSES:
        bot = who("Member", "agent", clearance=clearance)
        for effect in ("write", "send"):
            assert not enter(bot, effect, OPEN, ["confidential"])
            assert not enter(bot, effect, OPEN, ["open", "restricted", "internal"])
            assert enter(bot, effect, OPEN, ["open"])
    bot = who("Member", "agent", clearance="confidential")
    assert enter(bot, "send", SECRET, ["confidential"])
    assert not enter(who("Member", "agent"), "send", SECRET, ["open"])

def test_unknown_group_source_or_class_is_refused():
    p = who("Member", clearance="restricted")
    assert not enter(p, "read", None)
    both = who("Owner", desktops=PLANT | {"finance"})
    assert not enter(both, "read", OPEN, desktop="finance"), "a group is reached only through its own desktop"
    assert not allowed(who("Member", "robot"), "read", "plant")
    assert not enter(p, "send", OPEN, sources=None)
    assert enter(p, "read", OPEN, sources=None)
    assert not enter(p, "send", OPEN, ["top secret"])
    assert not enter(p, "send", OPEN, ["open", "top secret"])
    assert not enter(p, "read", perm.Group("g", "plant", "secret"))
