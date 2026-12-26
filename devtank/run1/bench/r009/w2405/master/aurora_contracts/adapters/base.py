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

    def __init__(self, transport, gate, ledger):
        self.transport, self.gate, self.ledger = transport, gate, ledger
        self.by_name = {o.name: o for o in self.ops}

    def validate(self, op, args):
        """Component rules learned on the bench. Raise Refused."""

    def build(self, op, args):
        raise NotImplementedError

    hover = None          # set to a Hover adapter to have it screen effects

    def place(self, p, op, args, desktop, sources):
        """Where this call lands. An adapter that writes into groups checks classification here."""

    def screen(self, op, args):
        if self.hover is None or op.effect == "read":
            return None
        return self.hover.opinion({"op": op.name, "args": args})

    def call(self, p, op_name, desktop, args=None, approval=None, sources=None, **checks):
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
        self.place(p, op, args, desktop, sources)
        self.gate.pass_through(p, "%s.%s" % (self.component, op_name), args, op.effect, desktop,
                               screen=self.screen(op, args), approval=approval, **checks)
        request = self.build(op, args)
        if op.effect != "read":
            self.ledger.emit("admin.action", p.id, desktop,
                             data={"cat": self.component, "act": op_name, "obj": str(args.get(op.params[0], "")) if op.params else ""})
        return self.transport(request)
