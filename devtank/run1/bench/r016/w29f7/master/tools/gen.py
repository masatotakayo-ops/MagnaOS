#!/usr/bin/env python3
"""Write specs/<id>/{spec,plan,tasks}.md for every feature from features.json and the gap matrix.
Usage (from run1): python3 bench/r006/w8fc9/gen.py <matrix.md> <outdir>"""
import json, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import reuse_decision as reuse
import analyze
ROOT = pathlib.Path(__file__).resolve().parents[1]
FEATS = json.load(open(ROOT / "spec/features.json"))
CAND = json.load(open(ROOT / "spec/candidates.json"))
A = {"av": "agentverse", "noca": "noca", "os": "openshell", "ff": "freefall", "sf": "skyfall", "hv": "hover",
     "nm": "nemo", "la": "livekit_agents",
     "bz": "buzz", "lk": "livekit", "ta": "tauri", "kc": "keycloak"}
# id: (core contracts, adapter keys)
MAP = {
 "ask": ("job events permissions", "av"), "inbox": ("job events permissions", "bz av"), "decide": ("job permissions events", "av noca os"),
 "artifacts": ("job permissions", "av bz"), "people": ("permissions events", "bz"), "agents": ("job permissions", "bz av"),
 "groups": ("permissions events", "bz"), "meetings": ("events permissions job", "lk la"), "calendar": ("job permissions", "av"),
 "activity": ("job events", "av noca"), "projects": ("permissions job", "av"), "files": ("permissions", "av"),
 "terminal": ("permissions", "av"), "vscode": ("permissions", "av"), "engines": ("job settings", "av"),
 "mcp": ("permissions job", "av ff sf"), "store": ("permissions job", "av"), "gate": ("permissions", "av"),
 "opcap": ("permissions events", "av"), "workers": ("job events permissions", "noca os"), "wall": ("job events", "noca"),
 "teach": ("job permissions", "ff noca"), "flows": ("job events", "av"), "evolve": ("job permissions", "av"),
 "ledger": ("job events", "av"), "budgets": ("job settings events", "av"), "autonomy": ("permissions job settings", ""),
 "safety": ("permissions", "hv noca os ff nm"), "deskagent": ("permissions events", "ff sf hv"), "voice": ("events settings", "lk ta av"),
 "settings": ("settings permissions", "av kc"), "setup": ("settings permissions", "av kc"), "admincenter": ("permissions settings", "kc bz av"),
 "identity": ("permissions settings", "kc"), "compliance": ("events permissions settings", "bz"), "orgchart": ("permissions", "kc"),
 "integrations": ("job events permissions", ""), "passwords": ("permissions", "av"), "updates": ("job settings", "av"),
 "backups": ("job settings", "av"), "channels": ("events settings", "av"), "devices": ("events permissions", "av ta"),
 "network": ("settings permissions", ""), "airgap": ("settings job", "av"), "workspace": ("settings events", ""),
 "desktops": ("permissions settings", "av"), "personal": ("permissions settings", "av"), "widgets": ("events settings", "av"),
 "scapes": ("settings events", "ta"), "events": ("events settings", ""), "fidelity": ("events settings", "ta"),
 "languages": ("settings", "ta av"), "operability": ("permissions job events", ""), "search": ("permissions", "bz av"),
 "models": ("settings permissions job", "av"),
}
def rows(path):
    out = {}
    for line in open(path):
        c = [x.strip() for x in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if len(c) == 6 and c[0] in MAP: out[c[0]] = dict(zip("id status comp iface ev note".split(), c))
    return out
def clean(s):
    s = s.replace("\u2014", ",").replace("\u2013", " to ").replace("`", "")
    s = re.sub(r"\s*\[lic:[^\]]*\]", "", s).replace("[", "(").replace("]", ")")
    return re.sub(r"(?<![\w`])([\w.,:{}*<>~-]*/[\w./:{}*<>~,-]*)", lambda m: "`%s`" % m.group(1).rstrip(".,") + m.group(1)[len(m.group(1).rstrip(".,")):], s)
def missing(note):
    m = re.findall(r"(?:Missing:|No )[^.]*(?:\.(?=\w)[^.]*)*\.", note)
    return [clean(x.strip()) for x in m] or [clean(note.split("Reuse-first")[0].strip())]
def mods(i):
    core, ad = MAP[i]
    core = core.split() + [c for c in ("gate", "front") if c not in core.split()]
    return ["aurora_contracts." + c for c in core] + ["aurora_contracts.adapters." + A[a] for a in ad.split()]
def build(f, r, n):
    i, title = f["id"], f["feature"].replace("/", " or ")
    head, _, tail = title.partition(":")
    parts = [p.strip() for p in re.split(r",\s*(?:and\s+)?(?![^()]*\))", tail) if p.strip()] or [head]
    gaps = missing(r["note"]) if r["status"] != "covered" else []
    cm = mods(i); c = ", ".join("`%s`" % m for m in cm)
    names = [("%s: %s" % (head, p)) if p != head else head for p in parts]
    frs = ["System MUST provide %s." % x for x in names]
    adopted = re.search(analyze.ADOPTED, r["comp"])
    outside = sorted(set(re.findall(analyze.OUTSIDE, " ".join([f["feature"], r["comp"], clean(r["iface"])] + gaps))))
    if outside:
        leaves = ("outside services are involved (%s). Only unclassified data goes to them, each send passes the gate, "
                  "classified data never leaves the server, and air-gapped mode turns them off." % ", ".join(outside))
        keep = "Adopted parts are not forked; only unclassified data goes to outside services, through the gate"
    else:
        leaves = "no data leaves the server."
        keep = "Adopted parts are not forked; data stays on the server"
    second = ("%s; adopted parts are pinned and adapted from outside." % clean(r["comp"])) if adopted else \
        ("no adopted part is named for this feature. AURORA writes %s only after the reuse-first search is judged." % clean(r["comp"]))
    store = "The store of the adopted part; AURORA records keyed by the job model" if adopted else \
        "AURORA's own records on the company's server, keyed by the job model"
    platform = "The company's Linux server" + (", plus the member's own device (macOS and phone parts not run here)"
                                              if re.search(analyze.DEVICE, r["comp"]) else "")
    search = "\n\n**Search record**: `bench/reuse/%s.json` (cached; results not judged yet)" % i if r["status"] == "partial" else ""
    frs += ["System MUST deliver %s through this interface from the gap matrix: %s." % (head, clean(r["iface"]).rstrip("."))]
    frs += ["System MUST close this gap recorded in the gap matrix. %s" % g for g in gaps]
    frs += ["Users MUST be able to do each of the above by asking AURORA, by text and by voice.",
            "Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused."]
    fr = "\n".join("- **FR-%03d**: %s" % (k + 1, t) for k, t in enumerate(frs))
    spec = f"""# Feature Specification: {title}

**Feature Branch**: `{n:03d}-{i}`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "{title}" (feature `{i}`, mockup screen `{f['mockup']}`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use {head} on screen (Priority: P1)

A person opens the `{f['mockup']}` screen and uses {head}.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `{f['mockup']}` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use {parts[0]}, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of {head} without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for {parts[-1]}, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind {head} is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

{fr}

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of {head} has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of {head} happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **{r['status']}**, delivered by: {clean(r['comp'])}.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
"""
    plan = f"""# Implementation Plan: {title}

**Branch**: `{n:03d}-{i}` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: {c}

## Summary

{head} is delivered by {clean(r['comp'])}. Today the gap matrix marks it {r['status']}. {' '.join(gaps) or 'The adopted interface exists; write only the glue.'}

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: {clean(r['comp'])}

**Storage**: {store}

**Testing**: pytest against the contracts named above

**Target Platform**: {platform}

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: {keep}

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): {clean(r['iface'])}

**Evidence** (from the gap matrix): {clean(r['ev'])}{search}

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: {second}
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: {leaves}
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/{i}/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/{i}/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/{i}/` and imports only the contracts named above.
"""
    t = ["T001 Create `aurora/services/%s/` and import %s" % (i, c)]
    k = 2
    def add(s):
        nonlocal k; t.append("T%03d %s" % (k, s)); k += 1
    add("[US1] Contract test that fails when %s is broken, in `tests/contract/test_%s.py`" % (c, i))
    add("[US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_%s_gate.py`" % i)
    add("[US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_%s.py`" % i)
    if i == "setup":
        add("[US1] Test that fails when setup does not download NOCA's GPL archives from the publisher, or Redis is not 7.2")
        add("[US1] Make the installation package download NOCA's GPL archives from their publisher automatically during setup, with no customer step")
        add("[US1] Pin Redis to 7.2 in the installation package")
    if r["status"] != "covered":
        add("[US1] Judge the cached reuse-first search in `bench/reuse/%s.json`; write no new code until it shows nothing suitable or an adoption is chosen" % i)
    for x in names: add("[US1] Implement %s in `aurora/services/%s/`" % (x, i))
    for g in gaps:
        add("[US1] Test that fails while this gap is open. %s" % g)
        add("[US1] Close the gap. %s" % g)
    add("[US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_%s_ask.py`" % i)
    add("[US2] Register the actions of %s with the assistant and the gate" % head)
    tl = "\n".join("- [ ] " + x for x in t)
    tasks = f"""# Tasks: {title}

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

{tl.splitlines()[0]}

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

{chr(10).join(tl.splitlines()[1:])}

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
"""
    return {"spec.md": spec, "plan.md": plan, "tasks.md": tasks}
if __name__ == "__main__":
    R = rows(ROOT / "spec/matrix.md"); out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "specs"
    assert len(R) == len(FEATS) == 55, (len(R), len(FEATS))
    for n, f in enumerate(FEATS, 1):
        d = out / f["id"]; d.mkdir(parents=True, exist_ok=True)
        for name, text in build(f, R[f["id"]], n).items():
            if name == "plan.md" and f["id"] in CAND: text = reuse.apply(f["id"], text, CAND[f["id"]])
            (d / name).write_text(text)
    print("wrote", 3 * len(FEATS), "files to", out)
    import subprocess; subprocess.run([sys.executable, "-B", str(ROOT / "tools/designs.py"), str(ROOT), str(out)], check=True)
