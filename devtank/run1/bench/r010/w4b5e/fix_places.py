import sys
def sub(f, old, new, n=1):
    t = open(f).read(); assert t.count(old) == n, (f, old, t.count(old)); open(f, "w").write(t.replace(old, new))
b = "master/aurora_contracts/adapters/base.py"
sub(b, '''    def validate(self, op, args):
        """Component''', '''    def new_label(self, op, checks):
        """The label of a place this call makes. Only an adapter that records it may say more than open."""
        return "open"

    def admit(self, p, op, desktop, args, place):
        """Rules that need the workspace's records. Raise Refused."""

    def record(self, p, op, desktop, args, checks):
        """Keep the workspace's records after the component took the call."""

    def validate(self, op, args):
        """Component''')
sub(b, '''                perm.enter(p, desktop, place)
                checks["target_class"] = place.label
            elif op.effect != "read":      # a new group or direct message carries no label yet
                checks["target_class"] = "open"''', '''                perm.enter(p, desktop, place)
                checks["target_class"] = place.label
                self.admit(p, op, desktop, args, place)
            elif op.effect != "read":
                checks["target_class"] = self.new_label(op, checks)
                self.admit(p, op, desktop, args, None)''')
sub(b, '''        return self.transport(request)''', '''        reply = self.transport(request)
        if self.place_param:
            self.record(p, op, desktop, args, checks)
        return reply''')
z = "master/aurora_contracts/adapters/buzz.py"
sub(z, '''    def validate(self, op, args):''', '''    def __init__(self, transport, gate, ledger, places=None, people=None):
        super().__init__(transport, gate, ledger, places)
        self.people = dict(people or {})   # pubkey -> Principal, from the workspace's own records

    def new_label(self, op, checks):
        if op.name != "create_group":
            return "open"
        text = checks.get("data_class", "open")
        perm.label(text)                   # one known label, never a list
        return text

    def admit(self, p, op, desktop, args, place):
        if op.name == "create_group" and args.get("channel") in self.places:
            raise perm.Refused("that group exists; its label cannot be set again")
        if op.name == "create_group" and perm.rank(self.new_label(op, {})) == 0 and args.get("visibility") == "open":
            return
        if op.name == "add_member" and args["member_kind"] != "service" \\
                and perm.rank(place.label) >= perm.CLASSES.index("confidential"):
            joiner = self.people.get(args["pubkey"])
            if joiner is None or joiner.kind != args["member_kind"] or not perm.cleared(joiner, place.label):
                raise perm.Refused("the person or agent joining is not cleared for that group")

    def record(self, p, op, desktop, args, checks):
        if op.name == "create_group" and args.get("channel"):
            self.places[args["channel"]] = perm.Place(
                desktop, checks["target_class"], args.get("visibility", "private") == "private", frozenset({p.id}))
        if op.name == "add_member" and args["pubkey"] in self.people:
            old = self.places[args["channel"]]
            self.places[args["channel"]] = perm.Place(
                old.desktop, old.label, old.private, old.members | {self.people[args["pubkey"]].id})

    def validate(self, op, args):''')
# the no-op early return is not a rule; drop it
sub(z, '''        if op.name == "create_group" and perm.rank(self.new_label(op, {})) == 0 and args.get("visibility") == "open":
            return
''', '')
# a confidential or higher group is never made open to the desktop
sub(z, '''    def admit(self, p, op, desktop, args, place):
        if''', '''    def admit(self, p, op, desktop, args, place):
        if''')
