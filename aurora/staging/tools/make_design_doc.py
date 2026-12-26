"""Writes DESIGN.md. Every count is read from specs/, deploy/standins.json, and deploy/compose.yaml,
so the document cannot drift from them.  python3 tools/make_design_doc.py"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
from test_designs import arch, required

def read(*p):
    with open(os.path.join(ROOT, *p)) as f:
        return f.read()

def part(text, head):
    return text.split("## %s\n" % head, 1)[1].split("\n## ", 1)[0]

def services():
    rows = []
    for slug in sorted(required(arch())[0]):
        t = read("specs", slug, "design.md")
        fails = [l for l in part(t, "Failure modes").splitlines() if l.startswith("| ") and not l.startswith("| What breaks")]
        rows.append((slug, part(t, "Summary").strip(), len(re.findall(r"^- built ", part(t, "Interfaces"), re.M)),
                     len(re.findall(r"^- to build ", part(t, "Interfaces"), re.M)),
                     sum("todo " not in l for l in fails), sum("todo " in l for l in fails),
                     int(re.search(r"about (\d+) lines", part(t, "Cost")).group(1))))
    return rows

rows = services()
tot = [sum(r[i] for r in rows) for i in range(2, 7)]
reg = json.loads(read("deploy", "standins.json"))
out = [read("tools", "design_head.md").replace("{N}", str(len(rows))).replace("{BUILT}", str(tot[0]))
       .replace("{PLANNED}", str(tot[1])).replace("{TESTED}", str(tot[2])).replace("{TODO}", str(tot[3]))
       .replace("{FAILS}", str(tot[2] + tot[3])).replace("{LINES}", str(tot[4]))]
out += ["## 6. Designs per service and adapter (L1)", "",
        "Each row is `specs/<name>/design.md`, in the Spec Kit plan template, with interfaces, data, failure modes,",
        "cost, and test plan. Built and planned count interfaces. Tested and todo count failure modes that cite",
        "an existing test or name one to write. Lines is the estimate of product code and tests still to build.", "",
        "| Name | What it does | Built | Planned | Tested | Todo | Lines |", "|---|---|---|---|---|---|---|"]
out += ["| %s | %s | %d | %d | %d | %d | %d |" % r for r in rows]
out += ["| **Total (%d)** | | %d | %d | %d | %d | %d |" % (len(rows), *tot), "",
        "## 7. Stand-ins (L4)", "", "| Stand-in for | Stand-in now | Adapter | Plan to replace it | Check | By | Blocker |",
        "|---|---|---|---|---|---|---|"]
for r in reg["rows"]:
    p = r["replace"]
    out.append("| %s |" % " | ".join([r["stands_for"], r["standin"], r["adapter"] or "none yet",
                                     p["step"], p["check"], p["by"], p["blocker"]]))
out += ["", "Adopted parts with nothing, or only part, connected in the slice:", ""]
out += ["- %s: %s" % (k, v or "no adapter") for k, v in reg["not_connected"].items()]
with open(os.path.join(ROOT, "DESIGN.md"), "w") as f:
    f.write("\n".join(out) + "\n")
print("DESIGN.md:", len(rows), "designs,", len(reg["rows"]), "stand-ins")
