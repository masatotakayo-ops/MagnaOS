"""Hover's guard is code lifted into the gate, not a service. It may only make the gate stricter:
its keyword rules catch 9 of 32 risky actions (E0006), so its Allow releases nothing."""
from .. import permissions as perm
from ..gate import ALLOW, HOLD, BLOCK
from .base import Adapter, Op

VERDICTS = {"Allow": ALLOW, "Confirm": HOLD, "Block": BLOCK}

class Hover(Adapter):
    component = "hover"
    ops = (
        Op("screen_step", "read", "hover.judge", "Check this step", ("step",)),
    )

    def build(self, op, args):
        return {"call": "judge", "step": args["step"]}

    def opinion(self, step):
        """Gate verdict for a step. Unknown answers and errors block."""
        try:
            return VERDICTS.get(self.transport({"call": "judge", "step": step}), BLOCK)
        except Exception:
            return BLOCK
