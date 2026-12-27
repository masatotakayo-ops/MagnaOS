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
def detected():
    """(state, kind) of every failure-mode row's 'Detected by' cell."""
    out = []
    for slug in sorted(required(arch())[0]):
        for l in part(read("specs", slug, "design.md"), "Failure modes").splitlines():
            if l.startswith("| ") and not l.startswith("| What breaks"):
                m = re.match(r"(now|build|to build): (\w+) `", l.strip("|").split("|")[2].strip())
                if m:
                    out.append((m[1], m[2]))
    return out

det = detected()
n = lambda state, kind=None: sum(s == state and kind in (None, k) for s, k in det)
fired = json.loads(read("tools", "fired.json"))
out += ["## 5b. How a failure is noticed while running", "",
        "Every failure-mode table has a `Detected by` column, and the design test refuses a row without one.",
        "**%d of %d rows name a detection.** Only **%d have a signal today**; %d are noticed only by a check run" % (
            len(det), tot[2] + tot[3], n("now"), n("build")),
        "at build time, and %d are still to build. Of the %d today: %d refusals (only the caller learns of it)," % (
            n("to build"), n("now"), n("now", "refusal")),
        "%d events in the Ledger feed, %d start refusals, and %d health checks. No signal is pushed to an" % (
            n("now", "event"), n("now", "start"), n("now", "health")),
        "operator: a health state is seen only by someone who asks Docker.", "",
        "Carried from E0100, measured on the round 17 tree and not rerun here: `fire.py` ran each row's test under a tracer: the named signal fired in %d of %d rows." % (
            fired["fired"], fired["traced"]), ""]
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
