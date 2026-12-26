import json, sys
sys.path.insert(0, sys.argv[1]); from aurora_contracts.events import CATALOG, BadEvent, check_payload
ev = json.load(open(sys.argv[2])); bad = set(); ok = 0
for e in ev:
    if e["type"] not in CATALOG: bad.add(e["type"] + " not in catalog"); continue
    try: check_payload(e["type"], e["data"]); ok += 1
    except BadEvent as x: bad.add(str(x))
print("runtime events accepted: %d of %d, %d distinct types" % (ok, len(ev), len({e["type"] for e in ev}))); print(*sorted(bad), sep="\n")
