"""Rebuild data/events.json and data/settings.json from the spec. Usage: build_data.py RUN_FOLDER [--check]"""
import csv, json, os, re, sys
run = sys.argv[1]; here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "aurora_contracts", "data")
arch = open(run + "/bench/spec/architecture.md").read().split("### The event contract")[1].split("Quiet hours mute")[0]
cells = [c.strip().lstrip("|").strip() for c in arch.split("\n") if c.strip() and c.strip() != "|"]
rows = cells[cells.index("Visual") + 1:]
table = {}
for i in range(0, len(rows), 3):
    name, sound, visual = rows[i:i+3]
    parts = name.split(" and ")
    if len(parts) == 2:
        a, b = parts
        if "." not in b: b = a.split(".")[0] + "." + b
        sounds = sound.split(" and ") if " and " in sound else [sound, sound]
        for n, s in zip((a, b), sounds): table[n] = {"sound": s, "visual": visual, "source": "architecture"}
    else:
        table[name] = {"sound": sound.split(" (")[0].replace("the approve or deny cue", "approve-or-deny"), "visual": visual, "source": "architecture"}
mock = open(run + "/bench/spec/mockup.html").read()
emitted = set(re.findall(r"""(?:\bAUR\.emit|\bemit|\bE|\bev)\(\s*['"]([a-z]+\.[a-z]+)['"]""", mock))
for on in re.findall(r"""['"](airgap\.o[nf]+)['"]""", mock): emitted.add(on)
for n in sorted(emitted - set(table)):
    table[n] = {"sound": None, "visual": None, "source": "mockup-only"}
for n in ("job.failed", "job.cancelled"):
    table.setdefault(n, {"sound": None, "visual": None, "source": "added-by-contract"})
REQ = {"worker.step": ["id", "index", "total", "label"], "worker.held": ["id", "effect"], "worker.started": ["id", "name"],
       "budget.warn": ["id", "used", "cap"], "policy.block": ["id", "rule"], "setting.changed": ["key", "value"], "job.created": ["id"]}
for n, v in table.items(): v["required"] = REQ.get(n, [])
dump = json.load(open(run + "/bench/r004/wf96e/mockup_dump.json"))
split = {r["key"]: r for r in csv.DictReader(open(run + "/bench/r004/wf96e/split.tsv"), delimiter="\t")}
mockdef = {r["key"]: r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mockup_defaults.json")))}
NO_DEFAULT = {"me.name", "me.email"}   # the mockup shows its sample person; the real value comes from sign-in
settings = []
for d in dump["defs"]:
    r = split[d["key"]]
    owner = "AURORA" if r["verdict"] == "A" else r["held_by"]
    settings.append({"key": d["key"], "label": d["label"], "scope": d["scope"], "adminOnly": d["adminOnly"],
                     "owner": owner, "held": r["verdict"], "mockup_source": d["source"],
                     "default": None if d["key"] in NO_DEFAULT else mockdef[d["key"]]["shown"],
                     "lock": None})   # the mockup's sample locks are demo data, so none ships
bad = 0
for name, obj in (("events.json", table), ("settings.json", settings)):
    text = json.dumps(obj, indent=1, sort_keys=True) + "\n"; path = os.path.join(here, name)
    if "--check" in sys.argv:
        same = open(path).read() == text; bad += not same; print(name, "matches the spec" if same else "DRIFTED")
    else:
        open(path, "w").write(text)
import collections
print("events", len(table), dict(collections.Counter(v["source"] for v in table.values())))
print("mockup-only:", " ".join(sorted(k for k, v in table.items() if v["source"] == "mockup-only")))
print("settings", len(settings), dict(collections.Counter(s["held"] for s in settings)), sorted({s["scope"] for s in settings}), sorted({s["owner"] for s in settings}))
sys.exit(bad)
