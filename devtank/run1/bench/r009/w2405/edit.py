import sys
root = sys.argv[1]
def sub(rel, old, new, n=1):
    p = root + "/" + rel
    t = open(p).read()
    assert t.count(old) >= 1, (rel, old)
    open(p, "w").write(t.replace(old, new, n))

P = "aurora_contracts/permissions.py"
sub(P, "from dataclasses import dataclass\n", "import time\nfrom dataclasses import dataclass\n")
sub(P, '''def rank(c):
    return CLASSES.index(c)
''', '''DELEGABLE = ("Owner", "Admin", "Member")   # a Viewer or Guest is never a delegated admin

@dataclass(frozen=True)
class Group:
    """A group as AURORA records it. Its class comes from this record, never from the caller."""
    id: str
    desktop: str
    cls: str
    private: bool = False
    members: frozenset = frozenset()

def rank(c):
    if c not in CLASSES:
        raise Refused("unknown classification: %s" % c)
    return CLASSES.index(c)

def alive(p, now=None):
    """Refuse a principal that may do nothing at all. No clock given means the real clock."""
    if p is None or not p.authenticated:
        raise Refused("not signed in")
    if p.role not in ROLES:
        raise Refused("unknown role")
    if p.kind not in ("person", "agent"):
        raise Refused("unknown kind")
    if p.kind == "agent" and not p.owner:
        raise Refused("agent without an owner")
    if p.role == "Guest" and (not p.expires or (time.time() if now is None else now) >= p.expires):
        raise Refused("guest access ended")

def delegated(p):
    return p.admin_of if p.role in DELEGABLE else frozenset()
''')
a = open(root + "/" + P).read()
i = a.index('def check(p, effect'); j = a.index('def may_approve')
a = a[:i] + '''def check(p, effect, desktop, data_class="open", target_class=None, now=None):
    """Raise Refused unless the principal may even ask for this effect."""
    alive(p, now)
    if effect not in EFFECTS:
        raise Refused("unknown effect: %s" % effect)
    admin_of = delegated(p)
    if effect not in _ROLE_EFFECTS[p.role] and not (effect == "access" and desktop in admin_of):
        raise Refused("role %s may not %s" % (p.role, effect))
    if p.role != "Owner" and desktop not in p.desktops and desktop not in admin_of:
        raise Refused("not on desktop %s" % desktop)
    if rank(data_class) > rank(p.clearance):
        raise Refused("clearance too low")
    if target_class is not None and effect != "read" and rank(data_class) > rank(target_class):
        raise Refused("classified data may not flow into a lower place")

def check_group(p, effect, group, desktop, sources=None, now=None):
    """Entry to a group, and what may be put into it. sources: the classes of everything the content
    was made from, as AURORA recorded them; [] means typed fresh; None means unknown and is refused."""
    if group is None:
        raise Refused("unknown group")
    if desktop != group.desktop:
        raise Refused("that group is not on desktop %s" % desktop)
    alive(p, now)
    if (group.private or p.role == "Guest") and p.id not in group.members:
        raise Refused("not a member of this group")
    check(p, effect, desktop, data_class=group.cls, now=now)
    if effect != "read":
        if sources is None:
            raise Refused("name what this was made from")
        check(p, effect, desktop, data_class=classify_output(sources), target_class=group.cls, now=now)

''' + a[j:]
open(root + "/" + P, "w").write(a)
sub(P, '''    if approver is None or not approver.authenticated or approver.kind != "person":
        return False
''', '''    if approver is None or approver.kind != "person":
        return False
    try:
        alive(approver)
    except Refused:
        return False
''')
sub(P, 'if approver.role == "Admin" or desktop in approver.admin_of:', 'if approver.role == "Admin" or desktop in delegated(approver):')
sub(P, 'return desktop in approver.desktops or desktop in approver.admin_of', 'return desktop in approver.desktops or desktop in delegated(approver)')

S = "aurora_contracts/settings.py"
sub(S, '''        if p is None or not p.authenticated:
            raise perm.Refused("not signed in")
        if s["scope"] == "desktop":''', '''        perm.alive(p)
        if s["scope"] == "desktop":''')
sub(S, 'where not in p.desktops | p.admin_of:', 'where not in p.desktops | perm.delegated(p):')
sub(S, 'where in p.admin_of)', 'where in perm.delegated(p))')

B = "aurora_contracts/adapters/base.py"
sub(B, '''    def screen(self, op, args):''', '''    def place(self, p, op, args, desktop, sources):
        """Where this call lands. An adapter that writes into groups checks classification here."""

    def screen(self, op, args):''')
sub(B, 'approval=None, **checks):', 'approval=None, sources=None, **checks):')
sub(B, '''        self.gate.pass_through(p,''', '''        self.place(p, op, args, desktop, sources)
        self.gate.pass_through(p,''')

Z = "aurora_contracts/adapters/buzz.py"
sub(Z, '''    def validate(self, op, args):''', '''    def __init__(self, transport, gate, ledger, groups=None):
        """groups(channel id) -> perm.Group, AURORA's own record. With none, no group is known."""
        super().__init__(transport, gate, ledger)
        self.groups = groups or (lambda channel: None)

    def place(self, p, op, args, desktop, sources):
        if "channel" not in args:
            return
        if not isinstance(args["channel"], str):
            raise perm.Refused("channel is an id")
        # adding a member carries no content, so there is nothing to name
        perm.check_group(p, op.effect, self.groups(args["channel"]), desktop,
                         [] if op.name == "add_member" else sources)

    def validate(self, op, args):''')

T = "tests/test_adapters.py"
sub(T, '''def test_buzz_events(ledger, owner):
    ad, sent = make(A.Buzz, ledger)
    with pytest.raises(Held):
        ad.call(owner, "post", "plant", {"channel": "c", "text": "hi"})''', '''def test_buzz_events(ledger, owner):
    ad, sent = make(A.Buzz, ledger, groups={"c": perm.Group("c", "plant", "internal")}.get)
    with pytest.raises(Held):
        ad.call(owner, "post", "plant", {"channel": "c", "text": "hi"}, sources=[])''')
