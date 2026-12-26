
# ---- clearance of the joiner and of the approver, over the same socket ----
def person(role="Member", kind="person", **k):
    return who(role, kind, **k)

PER_P = frozenset({PER})
DIRECTORY = {"plain": person(), "conf": person(clearance="confidential"), "top": person(clearance="restricted"),
             "hr": person(grants=PER_P), "guest": person("Guest", grants=PER_P),
             "bot": person(kind="agent"), "botconf": person(kind="agent", clearance="confidential"),
             "bothr": person(kind="agent", grants=PER_P)}
ADDER = P("u", "Owner", clearance="restricted", grants=PER_P)
#          joiner: (confidential group, restricted group, Personnel group)   1 = may be added
JOIN = {"plain": (0, 0, 0), "conf": (1, 0, 0), "top": (1, 1, 0), "hr": (0, 0, 1), "guest": (0, 0, 0),
        "bot": (0, 0, 0), "botconf": (1, 0, 0), "bothr": (0, 0, 1), "stranger": (0, 0, 0)}
GROUPS = ("g_conf", "g_restr", "personnel")

def rooms(buzz):
    buzz.people = DIRECTORY
    buzz.places["g_conf"] = perm.Place("plant", "confidential")
    buzz.places["g_restr"] = perm.Place("plant", "restricted")

def add(channel, key, kind=None):
    return {"channel": channel, "pubkey": key,
            "member_kind": kind or (DIRECTORY[key].kind if key in DIRECTORY else "person")}

@pytest.mark.parametrize("key,i", [(k, i) for k in JOIN for i in range(3)])
def test_who_may_be_added_to_a_classified_group(relay, key, i):
    buzz, _, seen = relay
    rooms(buzz)
    args = add(GROUPS[i], key)
    if JOIN[key][i]:
        approved(buzz, ADDER, "add_member", "plant", args)
        assert len(seen) == 1
    else:
        with pytest.raises(perm.Refused):
            buzz.call(ADDER, "add_member", "plant", args)
        assert seen == [] and buzz.gate.pending == {}

def test_joiner_rule_holds_for_an_agent_asking_and_a_false_member_kind(relay):
    buzz, _, seen = relay
    rooms(buzz)
    asking = person(kind="agent", admin_of=PLANT, clearance="confidential")
    for p, args in ((asking, add("g_conf", "plain")), (asking, add("g_conf", "bot")),
                    (ADDER, add("g_conf", "botconf", "person")), (ADDER, add("general", "bot", "person"))):
        with pytest.raises(perm.Refused):
            buzz.call(p, "add_member", "plant", args)
    assert seen == []

def test_open_group_takes_an_unlisted_member_and_a_revoked_joiner_voids_the_approval(relay):
    buzz, _, seen = relay
    rooms(buzz)
    approved(buzz, ADDER, "add_member", "plant", add("general", "stranger"))
    with pytest.raises(Held) as h:
        buzz.call(ADDER, "add_member", "plant", add("g_conf", "conf"))
    token = buzz.gate.approve(h.value.item["id"], ADDER)
    buzz.people = dict(DIRECTORY, conf=person())
    with pytest.raises(perm.Refused):
        buzz.call(ADDER, "add_member", "plant", add("g_conf", "conf"), approval=token)
    assert len(seen) == 1

PM = dict(desktops=PLANT)
LOW = [P("o", "Owner"), P("a", "Admin", **PM), P("mo", "Member", **PM),
       P("d", "Member", admin_of=PLANT, clearance="restricted", **PM),     # a level never opens an area
       P("mo", "Member", kind="agent", owner="x", grants=PER_P, **PM)]

@pytest.mark.parametrize("asker", [who("Member", grants=PER_P), who("Member", "agent", grants=PER_P)], ids=["person", "agent"])
def test_approver_below_the_label_never_reaches_the_relay(relay, asker):
    buzz, _, seen = relay
    args = {"channel": "personnel", "text": "rota"}
    with pytest.raises(Held) as h:
        buzz.call(asker, "post", "plant", args)        # the label comes from the group alone
    item = h.value.item["id"]
    for low in LOW:
        with pytest.raises(perm.Refused):
            buzz.gate.approve(item, P(low.id if low.id != "mo" else asker.owner or asker.id, low.role, kind=low.kind,
                                      owner=low.owner, clearance=low.clearance, admin_of=low.admin_of,
                                      desktops=low.desktops, grants=low.grants))
    with pytest.raises(perm.Refused):
        buzz.call(asker, "post", "plant", args, approval="ok-" + item)
    assert seen == [] and item in buzz.gate.pending
    token = buzz.gate.approve(item, P("boss", "Owner", grants=PER_P))
    buzz.call(asker, "post", "plant", args, approval=token)
    assert len(seen) == 1
