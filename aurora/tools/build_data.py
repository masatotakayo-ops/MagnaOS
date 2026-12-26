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
FIELDS = {"admin.action": {"act": "str", "cat": "str", "obj": "str", "src": "str?"}, "airgap.off": {"src": "str"}, "airgap.on": {"src": "str"}, "artifact.created": {"id": "str", "name": "str", "type": "str"}, "budget.warn": {"cap": "num", "id": "str", "used": "num"}, "calendar.book": {"id": "str", "name": "str"}, "company.renamed": {"from": "str", "src": "str", "to": "str"}, "decision.done": {"by": "str?", "id": "str", "name": "str?", "outcome": "str"}, "decision.needed": {"body": "str?", "id": "str", "source": "str?", "title": "str?"}, "engine.connected": {"id": "str", "name": "str"}, "group.created": {"name": "str"}, "huddle.end": {"hid": "str", "src": "str?"}, "huddle.start": {"ags": "strs", "hid": "str", "ppl": "strs", "src": "str", "where": "str"}, "inbox.reply": {"id": "str", "to": "str"}, "job.cancelled": {"id": "str"}, "job.created": {"from": "str?", "id": "str"}, "job.failed": {"id": "str"}, "meeting.end": {"id": "str", "name": "str"}, "meeting.join": {"id": "str", "name": "str", "plat": "str"}, "meeting.notetaker": {"id": "str"}, "message.post": {"group": "str"}, "policy.block": {"id": "str", "rule": "str"}, "reaction.add": {"emoji": "str", "id": "str"}, "record.blocked": {"label": "str?", "reason": "str"}, "record.discard": {"steps": "int"}, "record.mic": {"on": "bool"}, "record.start": {"at": "num"}, "record.step": {"index": "int?", "label": "str"}, "record.stop": {"discarded": "bool?", "seconds": "num?", "steps": "int"}, "setting.changed": {"from": "scalar|null", "key": "str", "src": "str", "to": "scalar"}, "setup.done": {"airgap": "bool", "done": "strs", "path": "str", "skipped": "strs", "values": "obj", "workspace": "str", "written": "int"}, "store.installed": {"id": "str", "name": "str"}, "verify.fail": {"id": "str"}, "verify.pass": {"id": "str", "name": "str?"}, "window.resize": {"h": "int", "id": "str", "w": "int"}, "work.started": {"id": "str", "name": "str?"}, "worker.click": {"id": "str"}, "worker.done": {"id": "str"}, "worker.handback": {"id": "str"}, "worker.held": {"effect": "str", "id": "str"}, "worker.released": {"id": "str"}, "worker.started": {"id": "str", "name": "str"}, "worker.step": {"id": "str", "index": "int", "label": "str", "total": "int"}, "worker.takeover": {"id": "str"}, "workflow.created": {"id": "str", "name": "str", "steps": "strs?"}, "workflow.run": {"id": "str", "name": "str?"}, "workflow.scheduled": {"id": "str", "next": "str|null?", "when": "str|null"}, "workspace.mode": {"mode": "str", "src": "str"}, "workspace.switch": {"from": "str?", "index": "int?", "name": "str"}}
assert set(FIELDS) == set(table), sorted(set(FIELDS) ^ set(table))
for n, v in table.items():
    v["fields"] = FIELDS[n]; v["required"] = [k for k, t in FIELDS[n].items() if not t.endswith("?")]
dump = json.load(open(run + "/bench/r004/wf96e/mockup_dump.json"))
split = {r["key"]: r for r in csv.DictReader(open(run + "/bench/r004/wf96e/split.tsv"), delimiter="\t")}
settings = []
md = {x["key"]: x for x in json.load(open(os.path.join(here, "mockup_defaults.json")))}
IDENTITY = ("me.name", "me.email")   # demo person in the mockup; the sign-in part fills these
for d in dump["defs"]:
    r = split[d["key"]]
    m = md[d["key"]]
    owner = "AURORA" if r["verdict"] == "A" else r["held_by"]
    default = "" if d["key"] in IDENTITY else m["get"]
    e = {"key": d["key"], "label": d["label"], "scope": d["scope"], "adminOnly": d["adminOnly"],
         "default": default, "lock": "company" if m["locked"] else None, "type": type(default).__name__,
         "owner": owner, "held": r["verdict"], "mockup_source": d["source"]}
    if m["opts"] and not m["free"]:
        e["options"] = m["opts"]
    if m["type"] == "range":
        e["min"], e["max"] = m["min"], m["max"]
    settings.append(e)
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
