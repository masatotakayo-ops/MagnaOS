"""AURORA's mail adapter for the slice: the same shape as every other adapter. MOCK server behind it."""
from aurora_contracts.adapters.base import Adapter, Op

class Mail(Adapter):
    component = "mail"
    ops = (Op("send", "send", "mail", "Send this mail", ("to", "body")),)

    def build(self, op, args):
        return args
