"""Reference verify command that passes ledger_tamper.py.

  python3 ledger_verify.py LEDGER.jsonl HEADFILE KEYFILE
The head file and key file live where the ledger writer's user cannot rewrite them (deployment duty).
GUARD_OFF=name turns one guard off, so each guard can be seen to matter."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aurora_contracts import events

def verify(ledger, head, key):
    off = os.environ.get("GUARD_OFF", "")
    def pairs(p):
        if off != "dupkey" and len({k for k, _ in p}) != len(p):
            raise ValueError("repeated key")
        return dict(p)
    secret = b"test" if off == "key" else open(key, "rb").read().strip()
    if len(secret) < 16 and off != "key":
        return False
    led = events.Ledger(*events.hmac_keys(secret))
    led.events = [json.loads(l, object_pairs_hook=pairs) for l in open(ledger).read().splitlines() if l]
    if off != "fields" and any(set(e) != set(events.FIELDS) for e in led.events):
        return False
    return led.check(None if off == "head" else open(head).read().strip())

if __name__ == "__main__":
    try:
        ok = verify(*sys.argv[1:4])
    except Exception:
        ok = False
    sys.exit(0 if ok else 1)
