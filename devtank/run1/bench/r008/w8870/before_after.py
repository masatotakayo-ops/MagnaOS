import json, sys
sys.path.insert(0, sys.argv[1]); from aurora_contracts.events import check_payload, BadEvent
for p in sys.argv[2:]:
    s = json.load(open(p)); bad = []
    for x in s:
        try: check_payload(x["event"], x["data"])
        except BadEvent as e: bad.append("  line %d: %s" % (x["line"], e))
    print("%s: %d sites, %d refused" % (p.split('/')[-1], len(s), len(bad)), *bad, sep="\n")
