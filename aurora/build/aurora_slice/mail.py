"""AURORA's mail adapter for the slice: the same shape as every other adapter. MOCK server behind it."""
import json, os, urllib.request
from aurora_contracts.adapters.base import Adapter, Op

def outlet(sent):
    """Where an approved mail goes. With AURORA_MAIL_URL set it is posted there (a stand-in for a mail
    server); it is also kept in `sent`, which the screens count. Unset: the list only."""
    def send(args):
        url = os.environ.get("AURORA_MAIL_URL")
        if url:
            urllib.request.urlopen(urllib.request.Request(url, json.dumps(args).encode(),
                                   {"Content-Type": "application/json"}), timeout=10).close()
        sent.append(args)
    return send

class Mail(Adapter):
    component = "mail"
    ops = (Op("send", "send", "mail", "Send this mail", ("to", "body")),)

    def build(self, op, args):
        return args
