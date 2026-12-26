"""The E0056 Ledger.check as a command. Arguments: ledger, head file, and optionally --head to pass it."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aurora_contracts import events
led = events.Ledger(*events.hmac_keys())
led.events = [json.loads(l) for l in open(sys.argv[1]).read().splitlines() if l]
head = open(sys.argv[2]).read().strip() if "--head" in sys.argv else None
sys.exit(0 if led.check(head) else 1)
