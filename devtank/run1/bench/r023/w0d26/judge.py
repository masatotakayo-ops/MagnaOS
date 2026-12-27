#!/usr/bin/env python3
"""python3 judge.py [inventory.json] [measured.json] : exit 1 if the inventory disagrees with the served page."""
import hashlib, json, os, sys
W = os.path.dirname(os.path.abspath(__file__)); SPEC = os.path.join(W, "../../spec")
def judge(inv, m):
    bad = []
    if hashlib.sha256(open(SPEC + "/mockup.html", "rb").read()).hexdigest() != inv["mockup_sha256"]:
        bad.append("the mockup changed since the inventory was written")
    rows = {r["screen"]: r for r in inv["rows"]}
    if len(m["screens"]) < inv["screen_count"]:
        bad.append("only %d screens measured, %d expected" % (len(m["screens"]), inv["screen_count"]))
    bad += ["no row for screen " + s for s in m["screens"] if s not in rows]
    bad += ["row for a screen that was not found: " + s for s in rows if s not in m["screens"]]
    named = {f for r in rows.values() for f in r["features"]}
    bad += ["feature on no screen: " + f["id"] for f in json.load(open(SPEC + "/features.json")) if f["id"] not in named]
    for s, r in rows.items():
        if not r["reason"].strip(): bad.append("no reason: " + s)
        for route in r["api"] + r["unused"]:
            if not m["routes"].get(route, {}).get("known"): bad.append("%s claims a route the service does not have: %s" % (s, route))
        seen = m["screens"].get(s, {}).get("live")
        if r["backing"] == "mixed" and (not seen or not r["api"]): bad.append("claims server data, none shown: " + s)
        if r["backing"] == "stand-in" and seen: bad.append("shows server data but is listed as stand-in: " + s)
        if r["backing"] not in ("mixed", "stand-in"): bad.append("unknown backing: " + s)
    return bad
if __name__ == "__main__":
    a = sys.argv[1:] + ["", ""]
    bad = judge(json.load(open(a[0] or W + "/inventory.json")), json.load(open(a[1] or W + "/measured.json")))
    for b in bad: print("FAIL", b)
    print("%d failures" % len(bad)); sys.exit(1 if bad else 0)
