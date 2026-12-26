"""The shape every adapter shares: closed operation list, permission, gate, then the component."""
from dataclasses import dataclass
from .. import permissions as perm

@dataclass(frozen=True)
class Op:
    name: str
    effect: str          # one of permissions.EFFECTS, the worst this call can do
    surface: str         # key into data/surface.json: where the component offers it
    ask: str             # how a person asks AURORA for it
    params: tuple = ()     # required
    optional: tuple = ()

class Adapter:
    component = ""
    ops = ()

    place_param = None    # the argument that names a group or room, for adapters that have places

    def __init__(self, transport, gate, ledger, places=None):
        self.transport, self.gate, self.ledger = transport, gate, ledger
        self.places = dict(places or {})   # name -> permissions.Place, from the workspace's own records
        self.by_name = {o.name: o for o in self.ops}

    def new_label(self, op, args):
        """The label of a place this call makes. Only an adapter that records it may say more than open."""
        return "open"

    def admit(self, p, op, desktop, args, place):
        """Rules that need the workspace's records. Raise Refused."""

    def record(self, p, op, desktop, args, checks):
        """Keep the workspace's records after the component took the call."""

    def validate(self, op, args):
        """Component rules learned on the bench. Raise Refused."""

    def build(self, op, args):
        raise NotImplementedError

    hover = None          # set to a Hover adapter to have it screen effects

    def screen(self, op, args):
        if self.hover is None or op.effect == "read":
            return None
        return self.hover.opinion({"op": op.name, "args": args})

    def call(self, p, op_name, desktop, args=None, approval=None, **checks):
        args = dict(args or {})
        if p is None or not p.authenticated:
            raise perm.Refused("not signed in")
        op = self.by_name.get(op_name)
        if op is None:
            raise perm.Refused("%s has no operation %s" % (self.component, op_name))
        if not set(op.params) <= set(args) <= set(op.params) | set(op.optional):
            raise perm.Refused("%s takes %s and may take %s" % (op_name, list(op.params), list(op.optional)))
        try:
            self.validate(op, args)
        except (AttributeError, TypeError):
            raise perm.Refused("%s got an argument of the wrong type" % op_name)
        if self.place_param:
            if "target_class" in checks:
                raise perm.Refused("the label of a place comes from the workspace, not the caller")
            if self.place_param in op.params:
                name = args[self.place_param]
                place = self.places.get(name) if isinstance(name, str) else None
                perm.enter(p, desktop, place)
                checks["target_class"] = place.label
                self.admit(p, op, desktop, args, place)
            elif op.effect != "read":
                checks["target_class"] = self.new_label(op, args)
                if checks["target_class"] != "open":
                    checks.setdefault("data_class", checks["target_class"])
                self.admit(p, op, desktop, args, None)
        self.gate.pass_through(p, "%s.%s" % (self.component, op_name), args, op.effect, desktop,
                               screen=self.screen(op, args), approval=approval, **checks)
        request = self.build(op, args)
        if op.effect != "read":
            self.ledger.emit("admin.action", p.id, desktop,
                             data={"cat": self.component, "act": op_name, "obj": str(args.get(op.params[0], "")) if op.params else ""})
        try:
            reply = self.transport(request)
        except Exception:
            # the line above records the attempt; this one records that it did not happen
            if op.effect != "read":
                self.ledger.emit("admin.action", p.id, desktop,
                                 data={"cat": self.component, "act": op_name + " failed",
                                       "obj": str(args.get(op.params[0], "")) if op.params else ""})
            raise
        if self.place_param:
            self.record(p, op, desktop, args, checks)
        return reply
