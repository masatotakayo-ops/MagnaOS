#!/usr/bin/env python3
"""Apply: approver and joiner clearance. python3 -I edit.py <master dir>. Each anchor must occur once."""
import sys
from pathlib import Path
root = Path(sys.argv[1])

def sub(rel, old, new):
    f = root / rel
    t = f.read_text()
    assert t.count(old) == 1, "%s: anchor found %d times: %r" % (rel, t.count(old), old)
    f.write_text(t.replace(old, new))

def add(rel, text):
    with open(root / rel, "a") as f:
        f.write(text)

P, G = "aurora_contracts/permissions.py", "aurora_contracts/gate.py"
J, B, Z = "aurora_contracts/job.py", "aurora_contracts/adapters/base.py", "aurora_contracts/adapters/buzz.py"

# check() hands back every label the action touches, the agent's own taint included
sub(P, '        raise Refused("clearance too low")\n    if target_class is None:\n        return\n',
       '        raise Refused("clearance too low")\n    if target_class is None:\n        return tuple(sources)\n')
sub(P, '        raise Refused("classified data may not flow into a lower place")\n',
       '        raise Refused("classified data may not flow into a lower place")\n    return tuple(sources) + (target_class,)\n')

# the gate keeps them, asks the approver for each, and binds the approval to them
sub(G, '        perm.check(p, effect, desktop, **kw)\n',
       '        labels = tuple(sorted(set(perm.check(p, effect, desktop, **kw))))\n')
sub(G, '== (key, p.id, desktop):', '== (key, p.id, desktop, labels):')
sub(G, '"desktop": desktop, "requester": p.id,', '"desktop": desktop, "labels": labels, "requester": p.id,')
sub(G, '            raise perm.Refused("this person may not approve it")\n',
       '            raise perm.Refused("this person may not approve it")\n'
       '        if not all(perm.cleared(approver, s) for s in item["labels"]):\n'
       '            raise perm.Refused("the approver is not cleared for this data")\n')
sub(G, '(item["digest"], item["requester"], item["desktop"])', '(item["digest"], item["requester"], item["desktop"], item["labels"])')

# the job model is the other way to release a held effect
sub(J, '    _warned: bool = False\n', '    _warned: bool = False\n    held_data: tuple = ()\n')
sub(J, 'def hold(self, agent, effect, kind="send"):', 'def hold(self, agent, effect, kind="send", data=()):')
sub(J, '        self.held_effect = kind\n', '        self.held_effect, self.held_data = kind, tuple(data)\n')
sub(J, '            raise BadMove("this person may not release it")\n',
       '            raise BadMove("this person may not release it")\n'
       '        if not all(perm.cleared(approver, s) for s in self.held_data):\n'
       '            raise BadMove("this person is not cleared for this data")\n')

# joiner: a hook before the gate, so a refused add never becomes a Decide item
sub(B, '                checks["target_class"] = place.label\n',
       '                checks["target_class"] = place.label\n                self.admit(op, args, place)\n')
sub(B, '    hover = None          #', '    def admit(self, op, args, place):\n        """Rules that need the place. Raise Refused."""\n\n    hover = None          #')
sub(Z, '    def validate(self, op, args):\n',
'''    def __init__(self, transport, gate, ledger, places=None, people=None):
        super().__init__(transport, gate, ledger, places)
        self.people = {} if people is None else people  # pubkey -> Principal, from the workspace directory

    def admit(self, op, args, place):
        """Nobody joins a confidential, restricted, or area group without that clearance on record."""
        if op.name != "add_member":
            return
        area, level = perm.label(place.label)
        if not area and level < perm.CLASSES.index("confidential"):
            return
        joiner = self.people.get(args["pubkey"]) if isinstance(args["pubkey"], str) else None
        if joiner is None or joiner.kind != args["member_kind"]:
            raise perm.Refused("the joiner is not in the directory as that kind of member")
        if not perm.cleared(joiner, place.label):
            raise perm.Refused("the joiner is not cleared for that group")

    def validate(self, op, args):
''')

# an old test let an internal-clearance member approve a Personnel confidential post
sub("tests/test_adapters.py", 'P("mo", "Member", desktops=PLANT))\n    assert seen == []\n    buzz.call(CLEARED',
    'P("mo", "Member", desktops=PLANT, grants=frozenset({PER})))\n    assert seen == []\n    buzz.call(CLEARED')

add("tests/test_permissions.py", '''
# ---- the approver is cleared for what the action touches ----
_PER = "Personnel: confidential"

def _hold(who, **kw):
    g = Gate()
    with pytest.raises(Held) as h:
        g.pass_through(who, "mail.send", {}, "send", "plant", **kw)
    return g, h.value.item["id"]

def _bot(**k):
    return P("bot", "Member", kind="agent", owner="mo", desktops=PLANT, **k)

@pytest.mark.parametrize("requester,kw,have", [
    (P("mo", "Member", desktops=PLANT, clearance="confidential"), {"data_class": "confidential"}, {"clearance": "confidential"}),
    (P("mo", "Member", desktops=PLANT, grants=frozenset({_PER})), {"data_class": _PER}, {"grants": frozenset({_PER})}),
    (P("mo", "Member", desktops=PLANT, clearance="restricted"), {"target_class": "restricted"}, {"clearance": "restricted"}),
    (_bot(clearance="confidential"), {}, {"clearance": "confidential"}),
    (_bot(grants=frozenset({_PER})), {}, {"grants": frozenset({_PER})}),
], ids=["level", "area", "target place", "agent level taint", "agent area taint"])
def test_approver_below_the_label_is_refused(requester, kw, have):
    g, item = _hold(requester, **kw)
    for role in ("Owner", "Admin", "Member"):
        with pytest.raises(perm.Refused):
            g.approve(item, P("mo", role, desktops=PLANT))
    assert item in g.pending and not g._approved
    g.approve(item, P("mo", "Member", desktops=PLANT, **have))

def test_approval_does_not_survive_a_higher_label():
    who = P("mo", "Member", desktops=PLANT, clearance="restricted")
    g, item = _hold(who, target_class="internal")
    token = g.approve(item, P("mo", "Member", desktops=PLANT))
    with pytest.raises(perm.Refused):
        g.pass_through(who, "mail.send", {}, "send", "plant", approval=token, target_class="restricted")
''')

add("tests/test_job.py", '''
def test_release_needs_clearance_for_the_held_data(ledger):
    j = make(ledger)
    j.start("worker")
    j.hold("worker", "send the rota", "send", data=("confidential",))
    plain = perm.Principal("mo", "Member", desktops=frozenset({"plant"}))
    with pytest.raises(BadMove):
        j.release(plain)
    assert j.state == "held"
    j.release(perm.Principal("mo", "Member", desktops=frozenset({"plant"}), clearance="confidential"))
    assert j.state == "running"
''')

add("tests/test_adapters.py", '''
# ---- clearance of the approver and of the joiner, over the same socket ----
def test_uncleared_approver_never_reaches_the_relay(relay):
    buzz, _, seen = relay
    args = {"channel": "personnel", "text": "rota"}
    for requester in (CLEARED, who("Member", grants=frozenset({PER}))):
        with pytest.raises(Held) as h:
            buzz.call(requester, "post", "plant", args)
        item = h.value.item
        with pytest.raises(perm.Refused):
            buzz.gate.approve(item["id"], P(item["owner"], "Member", desktops=PLANT))
        with pytest.raises(perm.Refused):
            buzz.call(requester, "post", "plant", args, approval="ok-" + item["id"])
    assert seen == []

JOINERS = {
    "plain": P("plain", "Member", desktops=PLANT),
    "plainbot": P("plainbot", "Member", kind="agent", owner="mo", desktops=PLANT),
    "guest": P("guest", "Guest", expires=SOON, grants=frozenset({PER})),
    "hr": P("hr", "Member", desktops=PLANT, grants=frozenset({PER})),
    "hrbot": P("hrbot", "Member", kind="agent", owner="mo", desktops=PLANT, grants=frozenset({PER})),
    "secret": P("secret", "Member", desktops=PLANT, clearance="restricted"),
}
PER_IN = "Personnel: internal"    # an area is closed at every level
HR = who("Owner", grants=frozenset({PER, PER_IN}), clearance="restricted")
ROOMS = {"lobby": PER_IN, "personnel": PER, "plans": "confidential", "vault": "restricted"}

def _room(buzz, name, people):
    buzz.people = people
    buzz.places = {name: perm.Place("plant", ROOMS[name], private=True, members=frozenset({"u"}))}

def _add(buzz, room, key, kind, **kw):
    return buzz.call(HR, "add_member", "plant", {"channel": room, "pubkey": key, "member_kind": kind}, **kw)

@pytest.mark.parametrize("room", sorted(ROOMS))
@pytest.mark.parametrize("key,kind", [("plain", "person"), ("plainbot", "agent"), ("guest", "person"),
                                      ("stranger", "person"), ("stranger", "agent"),
                                      ("hr", "agent"), ("hrbot", "person")])
def test_uncleared_joiner_never_reaches_the_relay(relay, room, key, kind):
    buzz, _, seen = relay
    _room(buzz, room, JOINERS)
    with pytest.raises(perm.Refused):
        _add(buzz, room, key, kind)
    assert seen == [] and not buzz.gate.pending

@pytest.mark.parametrize("room,key,kind", [("personnel", "hr", "person"), ("personnel", "hrbot", "agent"),
                                           ("plans", "secret", "person"), ("vault", "secret", "person")])
def test_cleared_joiner_is_added_after_approval(relay, room, key, kind):
    buzz, _, seen = relay
    _room(buzz, room, JOINERS)
    with pytest.raises(Held) as h:
        _add(buzz, room, key, kind)
    token = buzz.gate.approve(h.value.item["id"], HR)
    assert seen == []
    _add(buzz, room, key, kind, approval=token)
    assert len(seen) == 1

def test_clearance_lost_while_waiting_stops_the_add(relay):
    buzz, _, seen = relay
    _room(buzz, "personnel", dict(JOINERS))
    with pytest.raises(Held) as h:
        _add(buzz, "personnel", "hr", "person")
    token = buzz.gate.approve(h.value.item["id"], HR)
    buzz.people["hr"] = JOINERS["plain"]
    with pytest.raises(perm.Refused):
        _add(buzz, "personnel", "hr", "person", approval=token)
    assert seen == []
''')

add("breaks.py", '''BREAKS += [
 ('permissions', 'aurora_contracts/permissions.py', 'if target_class is None:\\n        return tuple(sources)', 'if target_class is None:\\n        return ()'),
 ('permissions', 'aurora_contracts/permissions.py', 'return tuple(sources) + (target_class,)', 'return tuple(sources)'),
 ('gate', 'aurora_contracts/gate.py', 'for s in item["labels"]):', 'for s in ()):'),
 ('gate', 'aurora_contracts/gate.py', '== (key, p.id, desktop, labels):', '[:3] == (key, p.id, desktop):'),
 ('job', 'aurora_contracts/job.py', 'for s in self.held_data):', 'for s in ()):'),
 ('adapters/base', 'aurora_contracts/adapters/base.py', 'self.admit(op, args, place)', 'pass'),
 ('adapters/buzz', 'aurora_contracts/adapters/buzz.py', 'if not perm.cleared(joiner, place.label):', 'if False:'),
 ('adapters/buzz', 'aurora_contracts/adapters/buzz.py', 'joiner is None or joiner.kind != args["member_kind"]', 'joiner is None'),
 ('adapters/buzz', 'aurora_contracts/adapters/buzz.py', 'level < perm.CLASSES.index("confidential")', 'level < perm.CLASSES.index("restricted")'),
 ('adapters/buzz', 'aurora_contracts/adapters/buzz.py', 'if not area and level', 'if level'),
]
''')
