"""Master adapters unchanged: does the Ledger record a call the component never took?"""
from aurora_contracts import events, permissions as perm
from aurora_slice import mocks
w = mocks.World(events.Ledger(*events.hmac_keys()))
owner = perm.Principal("maya", "Owner", desktops=frozenset({"plant"}))
n = len(w.ledger.events)
try:
    w.adapters["openshell"].call(owner, "create", "plant", {"name": "box"})
except perm.Refused as e:
    print("refused:", e)
print("ledger entries added:", [(e["type"], e["data"]) for e in w.ledger.events[n:]])
