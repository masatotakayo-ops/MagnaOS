def sub(f, old, new, n=1):
    t = open(f).read(); assert t.count(old) == n, (f, old, t.count(old)); open(f, "w").write(t.replace(old, new))
b = "master/aurora_contracts/adapters/base.py"
sub(b, 'checks["target_class"] = self.new_label(op, checks)', 'checks["target_class"] = self.new_label(op, args)\n                if checks["target_class"] != "open":\n                    checks.setdefault("data_class", checks["target_class"])')
sub(b, 'def new_label(self, op, checks):', 'def new_label(self, op, args):')
z = "master/aurora_contracts/adapters/buzz.py"
sub(z, '''    def new_label(self, op, checks):
        if op.name != "create_group":
            return "open"
        text = checks.get("data_class", "open")''', '''    def new_label(self, op, args):
        if op.name != "create_group":
            return "open"
        text = args.get("label", "open")''')
sub(z, '("channel", "visibility")', '("channel", "visibility", "label")')
sub(z, '''"visibility": "open" if data_class == "open" else "private"})]''', '''"visibility": "open" if data_class == "open" else "private",
                              "label": data_class})]''')
sub(z, '''            raise perm.Refused("that group exists; its label cannot be set again")''', '''            raise perm.Refused("that group exists; its label cannot be set again")
        if op.name == "create_group" and perm.rank(self.new_label(op, args)) >= perm.CLASSES.index("confidential") \\
                and args.get("visibility", "private") != "private":
            raise perm.Refused("a classified group is private")''')
p = "master/aurora_contracts/permissions.py"
sub(p, '''    if target_class is None:
        return
''', '''    if target_class is None:
        return sources
''')
sub(p, '''        raise Refused("classified data may not flow into a lower place")''', '''        raise Refused("classified data may not flow into a lower place")
    return sources + [target_class]''')
g = "master/aurora_contracts/gate.py"
sub(g, "        perm.check(p, effect, desktop, **kw)\n", "        labels = perm.check(p, effect, desktop, **kw)\n")
sub(g, '"digest": key}', '"digest": key, "labels": sorted(set(labels))}')
sub(g, '''            raise perm.Refused("this person may not approve it")''', '''            raise perm.Refused("this person may not approve it")
        if not all(perm.cleared(approver, c) for c in item["labels"]):
            raise perm.Refused("the approver is not cleared for what this action touches")''')
open("master/tests/test_adapters.py", "a").write('''
# ---- clearance of the joiner and of the approver (round 10) ----
CONF = "confidential"

def joiners(buzz):
    buzz.people = {"k-low": P("low", "Member", desktops=PLANT),
                   "k-bot": who("Member", "agent"),
                   "k-ok": P("ok", "Member", desktops=PLANT, grants=frozenset({PER}))}

@pytest.mark.parametrize("key,kind", [("k-low", "person"), ("k-bot", "agent"), ("k-nobody", "person"), ("k-ok", "agent")])
def test_an_uncleared_joiner_never_reaches_the_relay(relay, key, kind):
    buzz, _, seen = relay
    joiners(buzz)
    admin = P("u", "Admin", desktops=PLANT, grants=frozenset({PER}))
    with pytest.raises(perm.Refused):
        buzz.call(admin, "add_member", "plant", {"channel": "personnel", "pubkey": key, "member_kind": kind})
    assert seen == []

def test_a_cleared_joiner_is_added_after_a_cleared_person_approves(relay):
    buzz, _, seen = relay
    joiners(buzz)
    admin = P("u", "Admin", desktops=PLANT, grants=frozenset({PER}))
    args = {"channel": "personnel", "pubkey": "k-ok", "member_kind": "person"}
    with pytest.raises(Held) as h:
        buzz.call(admin, "add_member", "plant", args)
    with pytest.raises(perm.Refused):      # an Owner without the area grant may not approve it
        buzz.gate.approve(h.value.item["id"], P("boss", "Owner"))
    assert seen == []
    token = buzz.gate.approve(h.value.item["id"], admin)
    buzz.call(admin, "add_member", "plant", args, approval=token)
    assert len(seen) == 1 and "ok" in buzz.places["personnel"].members

def test_an_approver_below_the_label_cannot_release_an_agents_post(relay):
    buzz, _, seen = relay
    args = {"channel": "personnel", "text": "rota"}
    with pytest.raises(Held) as h:
        buzz.call(CLEARED, "post", "plant", args, data_class=PER)
    for approver in (P("mo", "Member", desktops=PLANT), P("boss", "Owner"), P("a", "Admin", desktops=PLANT)):
        with pytest.raises(perm.Refused):
            buzz.gate.approve(h.value.item["id"], approver)
    assert seen == []

def test_a_new_groups_label_is_recorded_once_and_cannot_be_lowered(relay):
    buzz, _, seen = relay
    boss = P("u", "Owner", clearance="restricted")
    args = {"name": "plan", "type": "stream", "channel": "c-new", "label": CONF}
    with pytest.raises(perm.Refused):
        buzz.call(boss, "create_group", "plant", dict(args, visibility="open"))
    with pytest.raises(perm.Refused):
        buzz.call(P("u", "Member", desktops=PLANT), "create_group", "plant", args)
    assert seen == []
    buzz.call(boss, "create_group", "plant", args)
    assert buzz.places["c-new"].label == CONF and buzz.places["c-new"].private
    for again in (dict(args, label="open"), {"name": "x", "type": "stream", "channel": "personnel"}):
        with pytest.raises(perm.Refused):
            buzz.call(boss, "create_group", "plant", again)
    assert len(seen) == 1
''')
B = "master/breaks.py"
sub(B, "BREAKS = [\n", '''BREAKS = [
 ('gate', 'aurora_contracts/gate.py', 'if not all(perm.cleared(approver, c) for c in item["labels"]):', 'if False:'),
 ('adapters/buzz', 'aurora_contracts/adapters/buzz.py', 'if joiner is None or joiner.kind != args["member_kind"] or not perm.cleared(joiner, place.label):', 'if False:'),
 ('adapters/buzz', 'aurora_contracts/adapters/buzz.py', 'if op.name == "create_group" and args.get("channel") in self.places:', 'if False:'),
 ('adapters/buzz', 'aurora_contracts/adapters/buzz.py', 'and args.get("visibility", "private") != "private":', 'and False:'),
''')
# E0053's test let an owner without the grant approve a confidential post; under this rule the owner needs it
sub("master/tests/test_adapters.py", 'token = buzz.gate.approve(h.value.item["id"], P("mo", "Member", desktops=PLANT))\n    assert seen == []',
    'token = buzz.gate.approve(h.value.item["id"], P("mo", "Member", desktops=PLANT, grants=frozenset({PER})))\n    assert seen == []')
sub(B, ''' ('adapters/base', 'aurora_contracts/adapters/base.py', 'checks["target_class"] = "open"', 'pass'),''' if False else "BREAKS = [\n", "BREAKS = [\n")
t = open(B).read()
import re
t = re.sub(r"""^ \('adapters/base', 'aurora_contracts/adapters/base\.py', 'checks\["target_class"\] = "open"', 'pass'\),\n""",
           """ ('adapters/base', 'aurora_contracts/adapters/base.py', 'checks["target_class"] = self.new_label(op, args)', 'pass'),\n""", t, flags=re.M)
open(B, "w").write(t)
open("master/tests/test_permissions.py", "a").write('''
@pytest.mark.parametrize("approver", [perm.Principal("mo", "Member", desktops=frozenset({"plant"})),
    perm.Principal("boss", "Owner"), perm.Principal("ad", "Admin", desktops=frozenset({"plant"}))], ids=["member", "owner", "admin"])
def test_the_gate_refuses_an_approver_below_what_the_action_touches(approver):
    from aurora_contracts.gate import Gate, Held
    bot = perm.Principal("bot", "Member", kind="agent", owner="mo", desktops=frozenset({"plant"}),
                         grants=frozenset({"Personnel: confidential"}))
    g = Gate()
    with pytest.raises(Held) as h:
        g.pass_through(bot, "x.send", {}, "send", "plant", data_class="open", target_class="Personnel: confidential")
    with pytest.raises(perm.Refused):
        g.approve(h.value.item["id"], approver)
    assert g._approved == {}
''')
