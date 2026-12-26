#!/usr/bin/env python3
"""L3 check. Usage: python3 tools/l3check.py specs --matrix spec/matrix.md --package .
Proves shape, contract naming and consistency. Does NOT prove a plan is right or that a contract works."""
import json, re, sys, pathlib
sys.dont_write_bytecode = True
import reuse_decision
ROOT = pathlib.Path(__file__).resolve().parents[1]
T = ROOT / "templates"
CORE = "job events settings permissions front gate".split()
ADAPT = "agentverse noca openshell freefall skyfall hover buzz livekit tauri keycloak nemo livekit_agents".split()
NAMES = {"agentverse": "AgentVerse", "noca": "NOCA", "openshell": "OpenShell", "freefall": "Freefall", "skyfall": "Skyfall",
         "hover": "Hover", "buzz": "Buzz", "livekit": "LiveKit", "tauri": "Tauri", "keycloak": "Keycloak"}
NEED = {"spec.md": ["# Feature Specification:", "## User Scenarios & Testing", "### User Story 1", "### Edge Cases", "## Requirements",
                    "### Functional Requirements", "## Success Criteria", "### Measurable Outcomes", "## Assumptions"],
        "plan.md": ["# Implementation Plan:", "## Summary", "## Technical Context", "## Constitution Check", "## Project Structure",
                    "**Structure Decision**"],
        "tasks.md": ["# Tasks:", "## Phase 1:", "## Dependencies & Execution Order"]}
def placeholders():
    s = set()
    for n in ("spec", "plan", "tasks"):
        for m in re.findall(r"\[[^\]\n]+\](?!\()", (T / f"{n}-template.md").read_text()):
            if not re.fullmatch(r"\[(P|US\d|P\?|Story|ID| )\]", m): s.add(m)
    return s
def main(a):
    specs = pathlib.Path(a[0]); opt = dict(zip(a[1::2], a[2::2]))
    for n in NEED:  # the headings we demand must exist in the vendored templates
        tt = (T / n.replace(".md", "-template.md")).read_text()
        for h in NEED[n]: assert h.split(":")[0] in tt, ("heading not in template", h)
    feats = json.load(open(ROOT / "spec/features.json")); ph = placeholders()
    cand = json.load(open(ROOT / "spec/candidates.json"))
    comp, status = {}, {}
    if "--matrix" in opt:
        for line in open(opt["--matrix"]):
            c = [x.strip() for x in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if len(c) == 6: comp[c[0]] = c[2]; status[c[0]] = c[1]
    errs, bodies, ok, used = [], {}, 0, set()
    for f in feats:
        i = f["id"]; e = []; txt = {}
        for n in NEED:
            p = specs / i / n
            if not p.is_file(): e.append(f"{n} missing"); continue
            s = txt[n] = p.read_text()
            lines = s.splitlines()
            e += [f"{n} lacks '{h}'" for h in NEED[n] if not any(l.startswith(h) for l in lines)]
            left = sorted(x for x in ph if x in s) + [x for x in ("TXXX", "NEEDS CLARIFICATION", "ACTION REQUIRED") if x in s]
            if left: e.append(f"{n} keeps placeholder {left[0]}")
            prose = re.sub(r"```.*?```|`[^`]*`|\]\([^)]*\)|^\*\*[^*]+\*\*(?=:)", "", s, flags=re.S|re.M)
            if "\u2014" in s: e.append(f"{n} has an em dash")
            m = re.search(r"\b[A-Za-z]+/[A-Za-z]+\b", prose)
            if m: e.append(f"{n} uses a slash as punctuation: {m.group(0)}")
        if len(txt) == 3:
            sp, pl, ta = txt["spec.md"], txt["plan.md"], txt["tasks.md"]
            if f["feature"].replace("/", " or ") not in sp: e.append("spec.md does not name its feature")
            line = next((l for l in pl.splitlines() if l.startswith("**Contracts**:")), "")
            mods = re.findall(r"aurora_contracts\.([a-z_.]+)", line)
            if not mods: e.append("plan.md names no contract")
            for m in mods:
                used.add(m)
                if not (m in CORE or (m.startswith("adapters.") and m[9:] in ADAPT)): e.append(f"unknown contract {m}")
                if f"aurora_contracts.{m}" not in ta: e.append(f"tasks.md never uses {m}")
            for k, v in NAMES.items():
                if re.search(rf"\b{v}\b", comp.get(i, "")) and "adapters." + k not in mods:
                    e.append(f"matrix delivers by {v} but plan lacks adapters.{k}")
            if status.get(i) == "missing":
                sec = re.search(r"^%s\n.*?(?=^## |\Z)" % reuse_decision.HEAD, pl, re.M | re.S)
                have = [x for x in (sec.group(0).splitlines() if sec else []) if x]
                want = [x for x in reuse_decision.block(i, cand[i]).splitlines() if x] if i in cand else None
                if have != want:
                    e.append("missing row: plan lacks its reuse-first candidate, licence, and reason")
                if "ev/reuse/" in pl: e.append("plan.md cites the broken path ev/reuse")
            if status.get(i) in ("partial", "missing") and "Close the gap." not in ta: e.append("matrix gap has no task")
            ids = re.findall(r"^- \[ \] (T\d{3}) ", ta, re.M)
            if not ids or len(ids) != len(set(ids)): e.append("task ids absent or repeated")
            tl = [l for l in ta.splitlines() if re.match(r"- \[ \] T\d{3} ", l)]
            for st in re.findall(r"^### User Story (\d)", sp, re.M):
                mine = [l for l in tl if f"[US{st}]" in l]
                if not mine or "test" not in mine[0].lower(): e.append(f"story {st} has no test task first")
            fr = tuple(re.sub(re.escape(f["feature"].split(":")[0]), "X", x) for x in re.findall(r"^- \*\*FR-\d+\*\*: (.*)", sp, re.M))
            if not fr: e.append("spec.md has no requirements")
            elif fr in bodies: e.append(f"requirements identical to {bodies[fr]}")
            else: bodies[fr] = i
        errs += [f"{i}: {x}" for x in e]; ok += not e
    pkg = opt.get("--package")
    if pkg:
        for m in sorted(used):
            base = pathlib.Path(pkg, "aurora_contracts", *m.split("."))
            if not (base.with_suffix(".py").is_file() or (base / "__init__.py").is_file()):
                errs.append(f"package: aurora_contracts.{m} is named by plans but does not exist"); 
    print("\n".join(errs[:40]))
    res = "resolved against " + pkg if pkg else "NOT resolved (no --package)"
    print(f"L3 features clean: {ok}/{len(feats)}; errors: {len(errs)}; contracts named: {len(used)}, {res}")
    return 1 if errs else 0
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
