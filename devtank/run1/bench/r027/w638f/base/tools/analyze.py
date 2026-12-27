#!/usr/bin/env python3
"""Spec Kit analyze, as code: analyze.py [SPECS_DIR] [--matrix FILE]
Read-only. Passes (templates/commands/analyze.md): A duplication, D constitution alignment, E coverage,
F inconsistency. Each rule is one contradiction class; it reads words, not meaning, so a rule can
only find the classes listed in RULES. Exit 1 when anything is found."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
ADOPTED = r"\b(AgentVerse|NOCA|OpenShell|Freefall|Skyfall|Hover|Buzz|LiveKit|Tauri|Keycloak|Tailscale|Headscale)\b"
OUTSIDE = r"\b(Teams|Zoom|Webex|Gmail|Outlook|Google|Entra|Tailscale|[Cc]loud only|[Cc]loud models?)\b"
DEVICE = r"\b(Skyfall|Freefall|Tauri|PWA)\b"
RULES = {
    "D-III-contract": ("CRITICAL", "III: plan does not name the gate and front contracts that the gate requirement needs"),
    "D-III-task": ("CRITICAL", "III: no test task for refusing an unauthenticated call"),
    "D-I-voice": ("CRITICAL", "I: requirement says text and voice, no task covers voice"),
    "D-II-adapted": ("CRITICAL", "II: plan claims an adopted part is pinned where the matrix names none"),
    "D-II-reuse": ("CRITICAL", "II: new code is planned before the cached reuse-first search is judged"),
    "D-V-leaves": ("CRITICAL", "V: plan says data stays or never leaves, but the feature uses an outside service"),
    "D-VI-setup": ("HIGH", "VI: setup has no task to download NOCA's GPL archives and pin Redis"),
    "E-gap-test": ("HIGH", "IV: a gap is closed without its own failing test first"),
    "E-interface": ("MEDIUM", "a requirement (deliver through the matrix interface) has no task"),
    "F-store": ("HIGH", "plan stores data in an adopted part that the matrix does not name"),
    "F-device": ("HIGH", "plan targets only the server, but the feature runs on a user's device"),
    "A-repeat": ("LOW", "a requirement or task repeats its own name"),
}

def rows(path):
    out = {}
    for line in open(path):
        c = [x.strip() for x in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if len(c) == 6:
            out[c[0]] = (c[1], c[2])
    return out

def line(text, start):
    return next((l for l in text.splitlines() if l.startswith(start)), "")

def analyze(i, title, status, comp, spec, plan, tasks):
    found = []
    tl = [l for l in tasks.splitlines() if re.match(r"- \[ \] T\d{3} ", l)]
    frs = re.findall(r"^- \*\*FR-\d+\*\*: (.*)", spec, re.M)
    contracts = line(plan, "**Contracts**:")
    if any("safety gate" in f for f in frs):
        if not all("`aurora_contracts.%s`" % m in contracts for m in ("gate", "front")):
            found.append("D-III-contract")
        if not any(re.search(r"\] T\d+ \[US1\] Test that fails when an unauthenticated call is not refused", l) for l in tl):
            found.append("D-III-task")
    if any("by text and by voice" in f for f in frs) and not any(re.search(r"\] T\d+ \[US2\] Contract test .*by text and by voice", l) for l in tl):
        found.append("D-I-voice")
    adopted = re.search(ADOPTED, comp)
    two = line(plan, "- II ")
    if not adopted and re.search(r"(?<!not )pinned and adapted", two):
        found.append("D-II-adapted")
    if status != "covered":
        judged = next((k for k, l in enumerate(tl) if re.search(r"\] T\d+ \[US1\] Judge the cached reuse-first search", l)), None)
        code = next((k for k, l in enumerate(tl) if re.search(r"\] T\d+ (\[US\d\] )?(Implement|Close the gap)", l)), len(tl))
        if judged is None or judged > code or "`bench/reuse/%s.json`" % i not in plan:
            found.append("D-II-reuse")
    outside = re.search(OUTSIDE, title + " " + comp + " " + " ".join(frs))
    if outside and (re.search(r"no data leaves the server|data stays on the server", plan)
                    or "classified data never leaves the server" not in line(plan, "- V ")):
        found.append("D-V-leaves")
    if i == "setup" and not (any(re.search(r"\[US1\] Make the installation package download .*GPL.*automatically during setup", l) for l in tl)
                             and any(re.search(r"\[US1\] Pin Redis to 7\.2", l) for l in tl)):
        found.append("D-VI-setup")
    for k, l in enumerate(tl):
        m = re.search(r"\] T\d+ \[US\d\] Close the gap\. (.*)", l)
        if m and not any(x.split("[US1] ", 1)[-1] == "Test that fails while this gap is open. " + m.group(1) for x in tl[:k]):
            found.append("E-gap-test")
            break
    if any("this interface from the gap matrix" in f for f in frs) and not any(
            re.search(r"\] T\d+ \[US1\] Test that fails when the interface named in plan\.md does not answer", l) for l in tl):
        found.append("E-interface")
    if not adopted and re.search(r"adopted part", line(plan, "**Storage**:")):
        found.append("F-store")
    if re.search(DEVICE, comp) and "plus the member's own device" not in line(plan, "**Target Platform**:"):
        found.append("F-device")
    if any(re.search(r"(?:provide|Implement) (.+): \1(?=\.$| in )", x) for x in frs + [re.sub(r".*?\] (?=Implement)", "", l) for l in tl]):
        found.append("A-repeat")
    return found

def run(specs, matrix):
    m = rows(matrix)
    out = []
    for f in json.loads((ROOT / "spec/features.json").read_text()):
        i = f["id"]
        docs = [(specs / i / n).read_text() for n in ("spec.md", "plan.md", "tasks.md")]
        out += [(i, r) for r in analyze(i, f["feature"], m[i][0], m[i][1], *docs)]
    return out

def report(found):
    head = ["Specification Analysis Report (Spec Kit analyze, run as code)", "",
            "| ID | Severity | Rule | Features | Summary |", "|----|----------|------|----------|---------|"]
    for k, (r, (sev, text)) in enumerate(RULES.items(), 1):
        ids = [i for i, x in found if x == r]
        head.append("| %s%d | %s | %s | %d: %s | %s |" % (r[0], k, sev, r, len(ids), " ".join(ids) or "none", text))
    crit = sum(RULES[r][0] == "CRITICAL" for _, r in found)
    return "\n".join(head + ["", "findings: %d; critical: %d; features with a finding: %d of 55" %
                             (len(found), crit, len({i for i, _ in found}))]) + "\n"

if __name__ == "__main__":
    a = sys.argv[1:]
    matrix = a.pop(a.index("--matrix") + 1) if "--matrix" in a else ROOT / "spec/matrix.md"
    a = [x for x in a if x != "--matrix"]
    found = run(pathlib.Path(a[0]) if a else ROOT / "specs", matrix)
    print(report(found), end="")
    sys.exit(1 if found else 0)
