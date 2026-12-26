#!/usr/bin/env python3
"""python3 apply.py <master>: clearance of approvers and joiners (repairs E0053). Every old text must occur once."""
import sys
from pathlib import Path
root = Path(sys.argv[1])
HERE = Path(__file__).resolve().parent

def sub(rel, old, new):
    f = root / rel
    s = f.read_text()
    assert s.count(old) == 1, (rel, old, s.count(old))
    f.write_text(s.replace(old, new))

P = "aurora_contracts/permissions.py"
sub(P, '''def check(p, effect, desktop, data_class="open",''', '''def touched(p, effect, data_class="open", target_class=None):
    """Every label an action touches: its sources, what a writing agent is cleared for, and the place."""
    sources = list(data_class) if isinstance(data_class, (tuple, list, set, frozenset)) else [data_class]
    if p.kind == "agent" and effect != "read":      # what an agent is cleared for taints what it writes
        sources += sorted(p.grants)
        if rank(p.clearance) > CLASSES.index("internal"):
            sources.append(p.clearance)
    return sources if target_class is None else sources + [target_class]

def check(p, effect, desktop, data_class="open",''')
sub(P, '''    sources = list(data_class) if isinstance(data_class, (tuple, list, set, frozenset)) else [data_class]
    if p.kind == "agent" and effect != "read":      # what an agent is cleared for taints what it writes
        sources += sorted(p.grants)
        if rank(p.clearance) > CLASSES.index("internal"):
            sources.append(p.clearance)
    if not all''', '''    sources = touched(p, effect, data_class)
    if not all''')

G = "aurora_contracts/gate.py"
sub(G, '''        key = digest(op, args)
        if approval''', '''        key = digest(op, args)
        labels = tuple(sorted(set(perm.touched(p, effect, kw.get("data_class", "open"), kw.get("target_class")))))
        if approval''')
sub(G, '== (key, p.id, desktop):', '== (key, p.id, desktop, labels):')
sub(G, '"owner": p.owner or p.id,', '"owner": p.owner or p.id, "labels": labels,')
sub(G, '(item["digest"], item["requester"], item["desktop"])', '(item["digest"], item["requester"], item["desktop"], item["labels"])')
sub(G, '''            raise perm.Refused("this person may not approve it")
''', '''            raise perm.Refused("this person may not approve it")
        if not all(perm.cleared(approver, c) for c in item["labels"]):
            raise perm.Refused("the approver is not cleared for what this action touches")
''')
if "def hold(self, p, op" in (root / G).read_text():      # E0050/E0051 gate: hold() builds the item
    sub(G, "desktop, via=None):", "desktop, via=None, labels=()):")
    sub(G, "raise Held(self.hold(p, op, args, effect, desktop))", "raise Held(self.hold(p, op, args, effect, desktop, labels=labels))")

J = "aurora_contracts/job.py"
sub(J, '''    _warned: bool = False
''', '''    _warned: bool = False
    held_labels: tuple = ()
''')
sub(J, 'def hold(self, agent, effect, kind="send"):', 'def hold(self, agent, effect, kind="send", labels=()):')
sub(J, "self.held_effect = kind\n", "self.held_effect, self.held_labels = kind, tuple(labels)\n")
sub(J, '''            raise BadMove("this person may not release it")
''', '''            raise BadMove("this person may not release it")
        if not all(perm.cleared(approver, c) for c in self.held_labels):
            raise BadMove("this person is not cleared for what the job waits on")
''')

B = "aurora_contracts/adapters/buzz.py"
sub(B, '''    def validate(self, op, args):''', '''    def __init__(self, transport, gate, ledger, places=None, people=None):
        super().__init__(transport, gate, ledger, places)
        self.people = dict(people or {})   # pubkey -> Principal, from the workspace directory

    def admit(self, args):
        """A confidential, restricted, or area group takes only a joiner the directory shows as cleared."""
        joiner = self.people.get(args["pubkey"])
        kind = {"service": "agent"}.get(args["member_kind"], args["member_kind"])
        if joiner is not None and joiner.kind != kind:
            raise perm.Refused("the directory says this member is a %s" % joiner.kind)
        place = self.places.get(args["channel"])
        if place is None:                  # the base adapter refuses an unknown place
            return
        area, level = perm.label(place.label)
        if not area and level < perm.CLASSES.index("confidential"):
            return
        if joiner is None:
            raise perm.Refused("unknown member: not in the directory")
        perm.signed_in(joiner)
        if not perm.cleared(joiner, place.label):
            raise perm.Refused("the joiner is not cleared for that group")

    def validate(self, op, args):''')
s = (root / B).read_text()
i = s.index('if op.name == "add_member" and args["member_kind"] not in')
j = s.index("\n", s.index("raise perm.Refused", i)) + 1
f = root / B
f.write_text(s[:j] + '        if op.name == "add_member":\n            self.admit(args)\n' + s[j:])

# the old test let an approver with no Personnel grant release a Personnel post
sub("tests/test_adapters.py", 'approve(h.value.item["id"], P("mo", "Member", desktops=PLANT))',
    'approve(h.value.item["id"], P("mo", "Member", desktops=PLANT, grants=frozenset({PER})))')
for name in ("test_adapters.py", "test_permissions.py", "test_job.py"):
    f = root / "tests" / name
    f.write_text(f.read_text() + (HERE / ("add_" + name)).read_text())
f = root / "breaks.py"
s = f.read_text().rstrip()
assert s.endswith("]")
f.write_text(s[:-1] + (HERE / "add_breaks.txt").read_text() + "]\n")
print("applied to", root)
