import json, sys
sys.path.insert(0, sys.argv[1]); from aurora_contracts.events import check_payload, BadEvent
r = json.load(open(sys.argv[2])); ev = r["events"]; bad = []
for e in ev:
    try: check_payload(e["type"], e["data"])
    except BadEvent as x: bad.append("%s: %s" % (e["phase"], x))
print("clicked:", r["did"], "| page errors:", r["errors"])
print("runtime events accepted: %d of %d, %d types" % (len(ev) - len(bad), len(ev), len({e["type"] for e in ev})), *sorted(set(bad)), sep="\n")
for e in ev:
    if e["phase"] in ("demo", "inbox", "meeting", "reaction") and e["type"].split(".")[0] in ("job", "decision", "reaction"):
        print("  ", e["phase"], e["type"], json.dumps(e["data"]))
need = [("inbox", "job.created"), ("meeting", "job.created"), ("reaction", "decision.done"), ("reaction", "reaction.add"), ("demo", "decision.needed")]
miss = [n for n in need if not any((e["phase"], e["type"]) == n for e in ev)]
plain = [e for e in ev if e["type"] == "decision.needed" and not e["data"].get("id")]
print("changed sites not seen:", miss, "| decision.needed with no id:", len(plain))
sys.exit(1 if bad or miss or plain or r["errors"] else 0)
