"""The adapter boundary. Each component has a CLOSED operation table. Anything not listed is
refused. 'read' needs a role; 'act' needs a one-use gate permit; 'refuse' is never forwarded.
The transport is the only thing that touches the component."""
from dataclasses import dataclass
from ..permissions import can, Denied

@dataclass(frozen=True)
class Op:
    kind: str                       # "read", "act" or "refuse"
    effects: tuple = ()
    pin: tuple = ()                 # (path inside the clone, text that must be there)
    wire: str = ""                  # what the transport is told to call

def read(wire, pin=(), ): return Op("read", (), pin, wire)
def act(wire, effects, pin=()): return Op("act", tuple(effects), pin, wire)
def refuse(wire, pin=()): return Op("refuse", (), pin, wire)

class BaseAdapter:
    name = ""
    version = ""                    # pinned commit of the clone, or "documentation"
    OPS = {}

    def __init__(self, gate, transport):
        self.gate, self.transport = gate, transport

    def validate(self, op, args, desktop):
        """Component-specific rule. Raise Denied to refuse. May return the arguments to send."""

    def permit(self, actor, desktop, op, args, answers, hints=()):
        spec = self.OPS[op]
        return self.gate.check(actor, desktop, self.name, op, args, spec.effects, answers, hints)

    def call(self, actor, desktop, op, args, permit=None, classification="internal"):
        spec = self.OPS.get(op)
        if spec is None or spec.kind == "refuse":
            raise Denied("%s: operation %s is not forwardable" % (self.name, op))
        send = self.validate(op, args, desktop) or args
        if spec.kind == "read":
            if not can(actor, desktop, "viewer", classification):
                raise Denied("no access")
        else:
            if not can(actor, desktop, "member", classification):
                raise Denied("no access")
            self.gate.redeem(permit, actor, desktop, self.name, op, args)
        return self.transport(spec.wire, send)
