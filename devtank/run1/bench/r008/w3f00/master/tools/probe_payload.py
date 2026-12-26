"""Values no ledger should sign, per typed field of a master. usage: probe_payload.py MASTER"""
import json, sys
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])
from aurora_contracts import events as ev
def good(t):
    return {"str": "a", "int": 1, "num": 1.5, "bool": True, "list": [], "strs": [], "obj": {}, "scalar": "a"}[t.rstrip("?").split("|")[0]]
NAN, INF = float("nan"), float("inf")
EVIL = {"num": [NAN, INF, -INF], "scalar": [NAN, INF], "strs": [[1], [None]], "list": [[{1}], [NAN], [object()]],
        "obj": [{"a": {1}}, {"a": NAN}, {1: 2, "1": 3}]}
kinds = {"ags": "strs", "ppl": "strs", "done": "strs", "skipped": "strs"}
got = n = 0; who = []
for name, spec in sorted(ev.CATALOG.items()):
    base = {k: good(t) for k, t in spec["fields"].items() if not t.endswith("?")}
    for k, t in spec["fields"].items():
        kind = kinds.get(k, t.rstrip("?").split("|")[0])
        for bad in EVIL.get(kind, []):
            n += 1
            try:
                ev.Ledger(lambda a, b: "s", lambda a, b, s: True).emit(name, "a", "plant", data=dict(base, **{k: bad})); got += 1; who.append("%s.%s" % (name, k))
            except ev.BadEvent:
                pass
            except (TypeError, ValueError):
                pass
print("unsignable values accepted: %d of %d" % (got, n)); print(" ".join(sorted(set(who))))
