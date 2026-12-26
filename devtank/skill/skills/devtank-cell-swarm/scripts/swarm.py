#!/usr/bin/env python3
"""Thinktank Cell Swarm - state machine for a long-running cell swarm.

All state lives in one run folder, so any session can resume a run:
    python3 swarm.py status RUN      -> prints where the run is and the next action

Round loop:  plan -> (dispatch cells) -> collect -> (dispatch referees) -> settle
Gate loop:   seal -> frame -> rounds ... -> gate --open -> gate --passed K --total N

Standard library only. No network. Paths are relative to the run folder.
"""
import argparse
import base64
import datetime
import difflib
import hashlib
import json
import math
import os
import random
import re
import sys
import tarfile
import zlib
from pathlib import Path

VERSION = 1
ROLES = ["EXP", "MICRO", "THEO", "PRED"]
HOME_KIND = {"EXP": "data", "MICRO": "probe", "THEO": "law", "PRED": "forecast"}
KINDS = ["data", "probe", "law", "forecast"]
EVIDENCE = ["run", "derived", "source", "crowd", "human"]
TRAITS = ["boldness", "build", "depth", "rigor", "abstraction", "novelty", "synthesis", "skepticism"]
ROLE_TRAITS = {"EXP": ("boldness", "build"), "MICRO": ("depth", "rigor"),
               "THEO": ("abstraction", "novelty"), "PRED": ("synthesis", "skepticism")}
MODES = ["full", "no-board", "unified", "siloed", "isolated", "guilds"]

GATES = [
    ("G1", "INVENTORY", "Establish what each adopted component really provides and what is missing: clone it, "
     "build or run what can run here, read its interfaces and licence, and map every feature in the "
     "specification (mockup, coverage document, engine document) to a component or a named AURORA service. "
     "End in the exact gap list."),
    ("G2", "CONTRACTS", "Write the contracts as code with tests: the job model, the event contract, the settings "
     "schema, the permission model and one adapter interface per adopted component. A contract without a "
     "test that can fail does not count."),
    ("G3", "SLICE", "Prove one thin vertical slice end to end on mocked hardware: ask, a worker does the task, it "
     "holds in Decide, the checker verifies it, the Ledger records it, the interface shows it. Try to break it."),
    ("G4", "DESIGN", "Turn the proven slice into a complete design per service: interfaces, data, failure modes, "
     "cost, and the test plan for the build."),
    ("G5", "BUILD", "Build the services and the interface to the level this bench allows and test the build "
     "against the design and the mockup, screen by screen."),
    ("G6", "HARDEN", "Find how it fails in the real world: security, prompt injection, air-gapped operation, "
     "scale, compliance, upgrade and rollback, fidelity drift. Fix or bound each one."),
    ("G7", "RELEASE", "Assemble the release: installer and first-run wizard, signed packages, runbook, test "
     "evidence, and the open risks with owners."),
]

# G2 was added after the cable-free energy run: without one merging cell, seven cells each rewrote
# the whole model in the same round, the copies disagreed and the score sat at 79 for three rounds.
OPENQ_MAX = 900   # characters per open question; at 300 the cells received questions cut mid-sentence
MASTER_GATES = {"G1": "gap matrix", "G2": "contracts branch", "G3": "slice branch", "G4": "design document", "G5": "build branch", "G6": "hardening branch", "G7": "release package"}

ROLE_TEXT = {
    "EXP": """EXP - builder. Make it run. Your product is DATA from code that ran.
- Pick the most important untested claim or gap on the whiteboard and build or run the smallest
  thing that settles it: a build, a test, a script, a working adapter, a measured comparison.
- Save every script, command and raw output in your work folder so the referee can re-run it with
  one command. Prefer the shared read-only clones in the bench cache over fresh downloads.
- Report what ran, the exact command, the result and what would change it. A clean failure with
  its error is a full contribution.""",
    "MICRO": """MICRO - inspector. Read the code. Your product is a PROBE: a check that finds gaps.
- Take a component or the current branch apart: its interfaces, data, extension points, licence,
  failure points, and what the specification needs that it lacks.
- Write a reusable check (a script, a test, a grep set, a diff against the mockup) that lets the
  others measure something they could not before, and show it working on at least one case.""",
    "THEO": """THEO - architect. Decide the shape. Your product is a LAW: a contract or design rule.
- Compress the accepted data and probes into an interface, schema, adapter boundary or design
  rule, written as code with a test where possible. Say what it predicts and what would break it.
- Build on entries by id. Prefer the simplest contract that fits; adopt before you write. If two
  designs disagree, write the test that separates them.""",
    "PRED": """PRED - verifier. Test before it exists. Your product is a FORECAST: acceptance tests.
- Assemble the swarm's current best answer to the gate goal in a few lines.
- Write the acceptance tests the answer must pass next (user journeys from the mockup, operability
  by asking AURORA, screen matches), each runnable or with a clear pass or fail.
- Name the weakest link. Your note to the others should say exactly what to build or check next.""",
}

DEFAULT_CONFIG = {
    "accept_gain_min": 2,        # referee gain 0-3; accepted at or above this
    "max_candidates": 1,         # per cell per round
    "run_seconds": 300,          # time budget a cell is told to give one bench run
    "caps": {"probe": 10, "law": 10, "forecast": 6},
    "stale_after": 6,            # rounds an unreferenced data/probe entry stays active
    "trunk_keep": 20,            # kept lines in the shared trunk
    "trunk_open": 4,             # open slots for new directions
    "genome_max": 8,             # lines in a cell's private genome
    "sim_threshold": 0.85,       # redundancy screen
    "rounds_per_gate_max": 12,
    "gate_ready_score": 80,      # validation score that makes a gate review due
    "gate_min_rounds": 2,
    "gate_pass_fraction": 0.75,  # share of sealed checks that must pass
    "plateau_rounds": 3,         # rounds with nothing accepted before an exploration burst
    "explore_rounds": 2,
    "referee_batch": 12,
    "guild_ratio": [3, 1, 3, 1],  # EXP:MICRO:THEO:PRED, used only in mode 'guilds'
}

# The purpose test: the owner's three pillars, word for word (21 December 2026, evening). Every run is judged
# on them before round 1, at the end of every gate and whenever a central claim falls. An idea that passes
# pillars 1 and 3 and fails pillar 2 by one method is not closed: the run searches for another way to realize it.
PURPOSE_RULES = [
    ("Transformative Impact",
     "Does the idea have the potential to create significant impact and fundamentally change existing paradigms?"),
    ("Scientific and Technological Feasibility",
     "Is the idea scientifically sound and technologically achievable?"),
    ("Commercial Value and Market Opportunity",
     "Does the idea present significant commercial value, market potential, and scalability?"),
]
PATHWAY_STATES = ("untested", "dead by method", "dead by law", "credible")
EVIDENCE_CLASSES = "proven principle / theoretical possibility / unvalidated hypothesis / fundamental impossibility"
PURPOSE_WORDS = ("met", "not met", "open")

CHARTER_TEMPLATE = """# Charter

This file is the swarm's shared starting point. Every cell reads it every round. Fill every
section, remove every TODO, then seal the first gate's checks and run `frame`.

## Idea
TODO: the idea in one paragraph, in plain words.

## Claim
TODO: the central claim, stated so that it can be wrong.
It is wrong if: TODO

## What is new
TODO: what this does that nothing known does. Say "unknown" where it is unknown.

## Bench
What can be executed here to get ground truth (code, simulation, calculation, CAD, data sets):
TODO
What counts as an experiment for this idea: TODO
What cannot be tested here and needs a person or a physical test: TODO

## Constraints
TODO: physics, budget, law, safety, materials, standards the idea must respect.

## Yardstick
TODO: the single basis every pass or fail is judged on, fixed before round 1. Name the benchmark the idea
must beat and how it is computed (usage or load basis, cost basis, source of each number). The benchmark
must not be one of the candidate answers, or a candidate can pass by beating itself. Say what counts as
"demonstrated" (measured and published) and that calculated or projected values must be labelled as such.
A script that uses another basis must convert to this one before it states a pass or fail.

## Kill criteria
TODO: the findings that would end the idea. Be specific.

## Purpose test
Every idea is judged on three pillars: before round 1, at the end of every gate and whenever a central
claim falls (`purpose`).
1. Transformative Impact: does the idea have the potential to create significant impact and fundamentally
   change existing paradigms?
   Met for this idea if: TODO
   Not met if: TODO
2. Scientific and Technological Feasibility: is the idea scientifically sound and technologically achievable?
   Met for this idea if: TODO (one pathway shown credible is enough)
   Not met only if: TODO (the law of nature that would rule out every pathway, not one method)
3. Commercial Value and Market Opportunity: does the idea present significant commercial value, market
   potential, and scalability?
   Met for this idea if: TODO
   Not met if: TODO

## Outcome and pathways
The outcome wanted, stated with no method in it (the "5", not the "1 + 4"): TODO
What the idea assumes, each marked as a law of nature or as a habit of current practice: TODO
The laws and principles that bound the outcome whatever the method: TODO
First pathways to the same outcome, however different in mechanism (also record each with `pathway --add`): TODO
"""

# --------------------------------------------------------------------------- helpers


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def die(msg):
    print("ERROR: " + msg)
    sys.exit(1)


def write_text(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def write_json(path, obj):
    write_text(path, json.dumps(obj, indent=1, ensure_ascii=False))


def read_json(path, default=None):
    path = Path(path)
    if not path.exists():
        if default is not None:
            return default
        die("missing file: %s" % path)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        die("bad JSON in %s: %s" % (path, exc))


def norm(text):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", str(text).lower())).strip()


def similarity(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return 0.0
    sa, sb = set(a.split()), set(b.split())
    jac = len(sa & sb) / max(1, len(sa | sb))
    return max(jac, difflib.SequenceMatcher(None, a, b).ratio())


def lock_write(path, obj):
    raw = zlib.compress(json.dumps(obj, ensure_ascii=False).encode("utf-8"))
    write_text(path, base64.b64encode(raw).decode("ascii"))


def lock_read(path):
    return json.loads(zlib.decompress(base64.b64decode(Path(path).read_text())).decode("utf-8"))


class Run:
    def __init__(self, root):
        self.root = Path(root)
        if not (self.root / "run.json").exists():
            die("%s is not a run folder (no run.json). Use `init` first." % root)
        self.meta = read_json(self.root / "run.json")
        self.board = read_json(self.root / "board.json")
        self.cfg = self.meta["config"]

    def save(self):
        write_json(self.root / "run.json", self.meta)
        write_json(self.root / "board.json", self.board)

    # --- gate info
    @property
    def gate(self):
        return GATES[self.meta["gate"]]

    def gate_id(self):
        return self.gate[0]

    def rdir(self, rnd=None):
        return self.root / "rounds" / ("r%03d" % (rnd or self.meta["round"]))

    def cells(self):
        return ["c%03d" % i for i in range(1, self.meta["cells"] + 1)]

    def cell_state(self, cid):
        return read_json(self.root / "cells" / cid / "state.json")

    def save_cell(self, cid, state):
        write_json(self.root / "cells" / cid / "state.json", state)

    def genome(self, cid):
        return read_json(self.root / "cells" / cid / "genome.json", default=[])

    def entries(self, status=None, kind=None):
        out = []
        for e in self.board["entries"].values():
            if status and e["status"] not in (status if isinstance(status, (list, tuple)) else [status]):
                continue
            if kind and e["kind"] != kind:
                continue
            out.append(e)
        return out

    def refs(self, eid):
        """Number of active or canon entries that build on this entry."""
        return sum(1 for e in self.entries(["active", "canon"]) if eid in e.get("builds_on", []))

    def value(self, e):
        return e.get("gain", 0) + 0.5 * self.refs(e["id"])

    def log(self, line):
        with open(self.root / "log.md", "a", encoding="utf-8") as fh:
            fh.write("- %s  %s\n" % (now(), line))


LEARN_CATS = ("orchestration", "infrastructure", "checks", "gates", "cells", "script", "user", "decision", "cost")
LEARNINGS_HEAD = ("# Learnings of this run\n\nOne line at the moment something goes wrong, costs time or needs a workaround. "
                  "They become the skill update at the end of the run.\n\n"
                  "Format: - [date] [round] [category] what happened | cost | what fixed it | rule to add\n\n")
DECISIONS_HEAD = ("# Decisions of this run\n\nEvery choice made for the user: by the user, by the orchestrator when it "
                  "fixed the frame, or automatically after the 10-minute timer. All are reversible by the user.\n\n"
                  "Format: - [date] [round] question | options | choice | reason | who decided\n\n")


def append_note(run, name, head, line):
    """Append one dated line to learnings.md or decisions.md; create the file for runs started before it existed."""
    path = run.root / name
    if not path.exists():
        write_text(path, head)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("- [%s] [round %d] %s\n" % (now(), run.meta.get("round", 0), line))


def cmd_learn(a):
    run = Run(a.run)
    append_note(run, "learnings.md", LEARNINGS_HEAD, "[%s] %s" % (a.cat, " ".join(a.text)))
    print("Learning recorded in %s" % (run.root / "learnings.md"))


def cmd_lead(a):
    """Name the leading master when two were accepted in one round (the referee's or scorer's choice)."""
    run = Run(a.run)
    e = run.board["entries"].get(a.entry)
    if not e or e.get("status") not in ("active", "canon") or not str(e.get("title", "")).upper().startswith("MASTER"):
        die("%s is not an accepted MASTER entry." % a.entry)
    run.meta["lead_master"] = a.entry
    run.log("leading master set to %s by the orchestrator" % a.entry)
    run.save()
    print("Leading master: %s  %s" % (a.entry, e["title"][:90]))


def cmd_decide(a):
    run = Run(a.run)
    who = "auto after 10 min" if a.auto else (a.who or "orchestrator")
    append_note(run, "decisions.md", DECISIONS_HEAD, "%s | %s" % (" ".join(a.text), who))
    if a.auto:
        append_note(run, "learnings.md", LEARNINGS_HEAD, "[decision] auto-decision: %s" % " ".join(a.text))
    print("Decision recorded in %s" % (run.root / "decisions.md"))


def purpose_last(meta):
    P = meta.get("purpose") or []
    return P[-1] if P else None


def cmd_purpose(a):
    """Record the verdict on the three pillars: before round 1, at the end of every gate, whenever a central
    claim falls. Pillar 1 or 3 not met stops the rounds until the owner decides. Pillar 2 can be 'not met' only
    when every recorded pathway is dead by a law of nature; a failed method leaves it open and the search goes on."""
    run = Run(a.run)
    meta = run.meta
    if a.owner_says:
        last = purpose_last(meta)
        if not last:
            die("no purpose verdict recorded yet. Record one first: purpose RUN \"met: why\" \"open: why\" \"not met: why\".")
        last["owner"] = " ".join(a.owner_says)
        append_note(run, "decisions.md", DECISIONS_HEAD, "purpose test, owner decided: %s | user" % last["owner"])
        run.log("purpose test: owner decision recorded")
        run.save()
        print("Owner decision recorded. Rounds may go on if that is what the owner said.")
        return
    if len(a.verdicts) != 3:
        die("give three verdicts, one per rule, each starting with met, not met or open and then the reason: "
            "purpose RUN \"met: ...\" \"open: ...\" \"not met: ...\"")
    V = []
    for i, v in enumerate(a.verdicts, 1):
        v = v.strip()
        word = next((w for w in ("not met", "met", "open") if v.lower().startswith(w)), None)
        reason = v[len(word):].lstrip(" :.-") if word else ""
        if not word or len(reason) < 12:
            die("verdict %d must start with met, not met or open, then say why in plain words (got: %s)" % (i, v[:60]))
        V.append({"rule": i, "verdict": word, "why": reason})
    P = meta.get("pathways") or []
    if V[1]["verdict"] == "not met" and (not P or any(x["state"] != "dead by law" for x in P)):
        die("pillar 2 cannot be 'not met' yet: %s. A failed method is not a failed idea. Record pillar 2 as "
            "open, mark the pathways that failed (`pathway RUN --dead N --kind method --why ...`) and add new ones."
            % ("no pathway is recorded" if not P else "%d of %d pathways are not dead by a law of nature"
               % (sum(1 for x in P if x["state"] != "dead by law"), len(P))))
    gid = run.gate[0]
    rec = {"gate": gid, "round": meta["round"], "when": now(), "verdicts": V}
    meta.setdefault("purpose", []).append(rec)
    L = ["", "## %s, gate %s, round %d" % (rec["when"], gid, meta["round"])]
    for v, (t, _) in zip(V, PURPOSE_RULES):
        L.append("%d. %s: **%s**. %s" % (v["rule"], t, v["verdict"].upper(), v["why"]))
    f = run.root / "purpose.md"
    head = "# Purpose test of this run\n\nThe three pillars, judged before round 1, at the end of every gate and whenever a central claim falls.\n"
    write_text(f, (f.read_text(encoding="utf-8") if f.exists() else head) + "\n".join(L) + "\n")
    run.log("purpose test at %s: %s" % (gid, ", ".join("%d %s" % (v["rule"], v["verdict"]) for v in V)))
    run.save()
    print("Purpose test recorded in %s" % f)
    for v, (t, _) in zip(V, PURPOSE_RULES):
        print("  %d. %s: %s" % (v["rule"], t, v["verdict"].upper()))
    bad = [v for v in V if v["verdict"] == "not met"]
    if bad:
        print("STOP: pillar %s not met. No new round may be planned. Send the owner the decision message now, in plain "
              "words, with the verdict on each pillar and the options. No timer may continue the run. Record the answer "
              "with `purpose RUN --owner-says \"...\"`, or `close RUN \"reason\"`." % ", ".join(str(v["rule"]) for v in bad))
    elif V[0]["verdict"] == "met" and V[2]["verdict"] == "met" and V[1]["verdict"] == "open":
        alive = [x for x in P if x["state"] in ("untested", "credible")]
        print("REALIZATION SEARCH: pillars 1 and 3 hold and pillar 2 is open. This is where the think tank works. Do not "
              "stop and do not close. %s Aim the next rounds at the pathways still alive and at new ones (`pathway`)."
              % ("%d pathway(s) alive." % len(alive) if alive else "No pathway is alive: add new ones now, by a different "
                 "mechanism, an indirect route or a combination from another field."))
        print("NEXT: put the three lines and the pathway list, in plain words, at the top of the report for this gate.")
    else:
        print("NEXT: put these three lines, in plain words, at the top of the report for this gate." +
              (" A pillar left open must name what would settle it." if any(v["verdict"] == "open" for v in V) else ""))


def write_pathways(run):
    P = run.meta.get("pathways") or []
    L = ["# Pathways to the outcome", "",
         "Every way found so far to reach the same outcome. A dead pathway is not a dead idea: the idea is closed only",
         "when every pathway is dead by a law of nature, or the owner closes it.", ""]
    for x in P:
        L.append("%d. **%s** - %s%s" % (x["id"], x["state"].upper(), x["text"], ("  \n   Why: " + x["why"]) if x.get("why") else ""))
    write_text(run.root / "pathways.md", "\n".join(L) + "\n")


def cmd_pathway(a):
    """The ledger of ways to realize the idea. add: a new pathway. dead: what killed it, and whether that is a
    limit of the method (the idea lives) or a law of nature. credible: a pathway shown scientifically defensible."""
    run = Run(a.run)
    P = run.meta.setdefault("pathways", [])
    def get(n):
        m = [x for x in P if x["id"] == n]
        if not m:
            die("no pathway %d. Run `pathway RUN` to list them." % n)
        return m[0]
    did = False
    for t in (a.add or []):
        t = t.strip()
        if len(t) < 15:
            die("say the pathway in one plain line: the mechanism and how it reaches the outcome.")
        P.append({"id": len(P) + 1, "text": t, "state": "untested", "round": run.meta["round"]}); did = True
    if a.dead is not None:
        if a.kind not in ("method", "law") or not a.why:
            die("pathway --dead N needs --kind method|law and --why \"what killed it, with the number\". method: a limit of "
                "today's parts, cost or practice. law: a law of nature that no engineering can pass.")
        x = get(a.dead); x["state"] = "dead by " + a.kind; x["why"] = " ".join(a.why); did = True
    if a.credible is not None:
        if not a.why:
            die("pathway --credible N needs --why \"the evidence that makes it scientifically defensible\".")
        x = get(a.credible); x["state"] = "credible"; x["why"] = " ".join(a.why); did = True
    if did:
        write_pathways(run); run.log("pathways: %s" % ", ".join("%d %s" % (x["id"], x["state"]) for x in P)); run.save()
        if run.meta["phase"] in ("plan", "gate", "frame"):
            build_trunk(run)
    if not P:
        print("No pathway recorded. Add the first ones: pathway RUN --add \"mechanism: how it reaches the outcome\" ...")
        return
    for x in P:
        print("%2d  %-15s %s%s" % (x["id"], x["state"], x["text"][:110], ("  | " + x["why"][:90]) if x.get("why") else ""))
    alive = [x for x in P if x["state"] in ("untested", "credible")]
    if not alive and any(x["state"] == "dead by method" for x in P):
        print("No pathway is alive, and at least one died only by method. The idea is not dead: add new pathways (a different "
              "mechanism, an indirect route, a combination from another field) before the next round.")
    elif not alive:
        print("Every pathway is dead by a law of nature. Show the owner the constraint in plain words; pillar 2 may now be recorded as not met.")


def cmd_close(a):
    """Close a run by decision (the user's, or the purpose test's) before its last gate. Not a kill:
    no kill criterion was met. The run folder stays complete and `reopen` puts it back."""
    run = Run(a.run)
    meta = run.meta
    if meta["phase"] == "done":
        die("the run is already closed (%s)." % meta.get("outcome", "-"))
    if meta["phase"] not in ("plan", "gate", "frame"):
        die("close a run between rounds (phase 'plan', 'gate' or 'frame'), not in phase '%s'. Finish or settle the round first." % meta["phase"])
    _p = purpose_last(meta)
    _P = meta.get("pathways") or []
    if _p and _p["verdicts"][0]["verdict"] == "met" and _p["verdicts"][2]["verdict"] == "met" \
            and not (a.owner_says or (_P and all(x["state"] == "dead by law" for x in _P))):
        die("this idea holds pillars 1 and 3. A failed method is not a failed idea, and no timer may close it. Go on "
            "with the search for another pathway (`pathway`), or, if the owner himself said to stop, close with "
            "`close RUN \"reason\" --owner-says \"his words\"`.")
    gid = run.gate[0]
    why = " ".join(a.reason).strip()
    if a.owner_says:
        why += " | owner: " + " ".join(a.owner_says)
    meta["closed"] = {"gate": gid, "round": meta["round"], "why": why, "phase_before": meta["phase"]}
    meta["phase"] = "done"
    meta["outcome"] = "closed at %s by decision: %s" % (gid, why)
    run.log("run CLOSED at gate %s after round %d by decision: %s" % (gid, meta["round"], why))
    append_note(run, "decisions.md", DECISIONS_HEAD, "run closed at %s after round %d: %s | %s" % (gid, meta["round"], why, a.who or "orchestrator"))
    run.save()
    print("Run closed at gate %s after round %d. No kill criterion was met; this is a decision, and `reopen` undoes it." % (gid, meta["round"]))
    print("NEXT: write the final report (say plainly that the run was closed and why), `film`, then the skill update.")


def cmd_reopen(a):
    run = Run(a.run)
    meta = run.meta
    c = meta.get("closed")
    if meta["phase"] != "done" or not c:
        die("only a run closed with `close` can be reopened (a killed or finished run cannot).")
    meta["phase"] = c.get("phase_before") or "plan"
    meta.pop("outcome", None)
    meta.setdefault("reopened", []).append({"gate": c["gate"], "round": c["round"]})
    meta.pop("closed", None)
    run.log("run REOPENED at gate %s, round %d" % (c["gate"], c["round"]))
    run.save()
    print("Run reopened at gate %s, round %d, phase %s." % (c["gate"], c["round"], meta["phase"]))
    print("NEXT: " + NEXT[meta["phase"]])


def charter_body(run):
    text = (run.root / "charter.md").read_text(encoding="utf-8")
    i = text.find("\n## ")
    body = (text[i + 1:] if i >= 0 else text).strip()
    return re.sub(r"(?m)^## ", "### ", body)


def crowd_runs(run):
    out = []
    base = run.root / "bench" / "crowd"
    if base.exists():
        for d in sorted(base.iterdir()):
            f = d / "run.json"
            if f.exists():
                try:
                    m = json.loads(f.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    continue
                out.append("- bench/crowd/%s - %s (round %s of %s, %s)" % (
                    d.name, m.get("question", "?"), m.get("round"), m.get("rounds"), m.get("phase")))
    return out


def propensity(state):
    w = {g: max(0.4, 1.0 + state["wins"].get(g, 0.0)) for g in ROLES}
    total = sum(w.values())
    return {g: w[g] / total for g in ROLES}


def dominant(state):
    p = propensity(state)
    return max(ROLES, key=lambda g: p[g])


def entry_line(e, with_statement=True):
    s = "- %s [%s] %s" % (e["id"], e["kind"], e["title"])
    if with_statement:
        s += " - " + e["statement"]
    return s


def write_entry_file(run, e):
    lines = ["# %s  [%s]  %s" % (e["id"], e["kind"], e["title"]), "",
             "Status: %s  |  round %s  |  gate %s  |  gain %s" % (e["status"], e["round"], e["gate"], e.get("gain", "-")),
             "", e["statement"], "",
             "Evidence (%s): %s" % (e["evidence"].get("type"), e["evidence"].get("path", "-")),
             "How to check: %s" % e["evidence"].get("how_to_check", "-"),
             "Builds on: %s" % (", ".join(e.get("builds_on", [])) or "-"),
             "Challenges: %s" % (", ".join(e.get("challenges", [])) or "-")]
    if e.get("reason"):
        lines += ["", "Referee: " + e["reason"]]
    write_text(run.root / "board" / "entries" / (e["id"] + ".md"), "\n".join(lines) + "\n")


# --------------------------------------------------------------------------- init / seal / frame


def cmd_init(a):
    root = Path(a.run)
    if (root / "run.json").exists():
        die("run already exists at %s" % root)
    if a.cells < 4:
        die("a swarm needs at least 4 cells (one per role can then emerge)")
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    cfg["rounds_per_gate_max"] = a.rounds
    rng = random.Random(a.seed)
    meta = {"version": VERSION, "idea": a.idea, "created": now(), "seed": a.seed, "mode": a.mode,
            "cells": a.cells, "gate": 0, "round": 0, "gate_round": 0, "phase": "frame",
            "config": cfg, "history": [], "explore_left": 0, "charter_sha": None,
            "open_questions": [], "gate_fails": 0, "next_id": 1, "lab": {}}
    write_json(root / "run.json", meta)
    write_json(root / "board.json", {"entries": {}, "notes": []})
    write_text(root / "charter.md", CHARTER_TEMPLATE.replace(
        "TODO: the idea in one paragraph, in plain words.", a.idea + "\n\nTODO: expand to one paragraph."))
    write_text(root / "trunk.md", "# Trunk\n\n(empty - no accepted entries yet)\n")
    write_text(root / "needs_human.md", "# Needs a person\n\nPhysical tests, purchases, permissions and "
               "expert calls the swarm cannot do itself. Nothing here is counted as proven.\n\n")
    write_text(root / "log.md", "# Run log\n\n- %s  run created: %d cells, mode %s, seed %d\n"
               % (now(), a.cells, a.mode, a.seed))
    write_text(root / "learnings.md", LEARNINGS_HEAD)
    write_text(root / "decisions.md", DECISIONS_HEAD)
    for d in ("bench", "gates", "locked", "rounds", "board/entries"):
        (root / d).mkdir(parents=True, exist_ok=True)
    for i in range(1, a.cells + 1):
        cid = "c%03d" % i
        traits = {t: round(0.5 + rng.uniform(-0.05, 0.05), 3) for t in TRAITS}
        write_json(root / "cells" / cid / "state.json",
                   {"id": cid, "traits": traits, "wins": {g: 0.0 for g in ROLES},
                    "roles": [], "accepted": [], "idle": 0})
        write_json(root / "cells" / cid / "genome.json", [])
    print("Run created at %s" % root)
    print("NEXT: fill %s (no TODO left), write the G1 checks file, run `seal`, then `frame`." % (root / "charter.md"))


def cmd_seal(a):
    run = Run(a.run)
    gid = a.gate or run.gate_id()
    if gid not in [g[0] for g in GATES]:
        die("unknown gate %s" % gid)
    src = Path(a.src)
    checks = read_json(src)
    for part in ("lab", "validation", "sealed"):
        if part not in checks or not isinstance(checks[part], list):
            die("checks file needs three lists: lab, validation, sealed")
        for i, c in enumerate(checks[part]):
            if not isinstance(c, dict) or not c.get("check"):
                die("%s[%d] needs a 'check' text" % (part, i))
            c.setdefault("id", "%s%d" % (part[0].upper(), i + 1))
    nl, nv, ns = len(checks["lab"]), len(checks["validation"]), len(checks["sealed"])
    if nl < 3 or nv < 4 or ns < nv:
        die("need at least 3 lab checks, 4 validation checks, and at least as many sealed checks as "
            "validation checks (got %d / %d / %d). The sealed set is the real exam; keep it the largest." % (nl, nv, ns))
    pool = {norm(c["check"]) for c in checks["lab"]}
    for c in checks["validation"] + checks["sealed"]:
        if norm(c["check"]) in pool:
            die("check %s repeats another check. Lab, validation and sealed sets must not overlap, "
                "or the swarm is graded on what it has already seen." % c["id"])
        pool.add(norm(c["check"]))
    lock_write(run.root / "locked" / (gid + ".lock"), {"validation": checks["validation"], "sealed": checks["sealed"]})
    run.meta["lab"][gid] = checks["lab"]
    if gid == run.gate_id():
        run.meta["gate_fails"] = 0
    run.log("sealed checks for %s: %d lab, %d validation, %d sealed" % (gid, nl, nv, ns))
    run.save()
    if not a.keep:
        src.unlink()
    print("Sealed %s: %d lab (visible to cells), %d validation (referee only), %d sealed (gate only)." % (gid, nl, nv, ns))
    if not a.keep:
        print("Source file deleted so cells cannot read it.")
    if run.meta.get("phase") == "frame":
        print("NEXT: `frame`")
    else:
        print("NEXT: `%s` (this gate is already framed; the fresh checks apply from the next packet)" % run.meta.get("phase"))


def cmd_frame(a):
    run = Run(a.run)
    charter = (run.root / "charter.md").read_text(encoding="utf-8")
    if "TODO" in charter:
        die("charter.md still has TODO lines. Fill every section first.")
    if len(charter.split()) < 120:
        die("charter.md is too thin (under 120 words). Cells start from this file; give them the real idea.")
    gid = run.gate_id()
    if run.meta["phase"] == "frame":
        if "## Purpose test" not in charter:
            die("charter.md has no \"## Purpose test\" section. Add it with the owner's three pillars (see SKILL.md, "
                "\"The purpose test\") and, for each, what would show it is met and not met for this idea.")
        last = purpose_last(run.meta)
        want = GATES[run.meta["gate"] - 1][0] if run.meta["gate"] > 0 else None
        if run.meta["gate"] == 0 and not last:
            die("record the purpose test before round 1: purpose RUN \"met: why\" \"open: why\" \"met: why\". "
                "If a rule cannot be met by the idea as stated, tell the owner before any round is run.")
        if want and (not last or last["gate"] not in (want, gid)):
            die("gate %s is closed but the purpose test was not recorded for it. Run `purpose RUN ...` (one verdict per "
                "pillar) and put the three lines and the pathway list at the top of the gate report, then `frame`." % want)
    if not (run.root / "locked" / (gid + ".lock")).exists():
        die("no sealed checks for %s. Write the checks file and run `seal` first." % gid)
    sha = hashlib.sha256(charter.encode("utf-8")).hexdigest()[:16]
    if run.meta["charter_sha"] and run.meta["charter_sha"] != sha:
        if not a.amend:
            die("charter.md changed since it was framed. Cells rely on it being fixed. "
                "If the change is deliberate, re-run with --amend \"reason\".")
        run.log("charter amended: " + a.amend)
    run.meta["charter_sha"] = sha
    if run.meta["phase"] != "frame":
        if a.amend:
            run.save()
            print("Charter amendment recorded. The run continues in phase '%s'." % run.meta["phase"])
            return
        die("run is in phase '%s', not 'frame'" % run.meta["phase"])
    run.meta["phase"] = "plan"
    run.log("framed gate %s %s" % (gid, run.gate[1]))
    run.save()
    print("Framed. Gate %s %s is open." % (gid, run.gate[1]))
    print("NEXT: `plan`")


# --------------------------------------------------------------------------- plan


def scarcity(run):
    act = run.entries("active")
    known = act + run.entries("canon")      # what earlier gates settled still counts as known
    n = {k: sum(1 for e in act if e["kind"] == k) for k in KINDS}
    n["probe"] = sum(1 for e in known if e["kind"] == "probe")
    cited = set()
    for e in act:
        cited.update(e.get("builds_on", []))
        cited.update(e.get("challenges", []))
    untested = sum(1 for e in act if e["kind"] in ("law", "forecast") and not any(
        e["id"] in (d.get("builds_on", []) + d.get("challenges", [])) for d in act if d["kind"] == "data"))
    unexplained = sum(1 for e in known if e["kind"] in ("data", "probe") and not any(
        e["id"] in l.get("builds_on", []) for l in known if l["kind"] == "law"))
    recent_fore = any(e["kind"] == "forecast" and e["round"] >= run.meta["round"] - 2 for e in act)
    s = {}
    s["MICRO"] = 1.65 if n["probe"] < 5 else (1.25 if n["probe"] < 10 else 0.75)
    s["THEO"] = min(1.70, 0.85 + 0.15 * unexplained)
    s["EXP"] = min(1.70, 0.90 + 0.20 * untested)
    if n["data"] < 5:
        s["EXP"] = max(s["EXP"], 1.50)
    s["PRED"] = 1.50 if ((n["law"] >= 2 or len(act) >= 12) and not recent_fore) else 0.60
    why = {"MICRO": "%d active probes" % n["probe"], "THEO": "%d data/probe entries no law explains" % unexplained,
           "EXP": "%d laws/forecasts untested, %d data entries" % (untested, n["data"]),
           "PRED": "%d laws, recent forecast: %s" % (n["law"], "yes" if recent_fore else "no")}
    return s, why


def assign_roles(run):
    meta, cfg = run.meta, run.cfg
    rng = random.Random(meta["seed"] * 1000 + meta["round"])
    cells = run.cells()
    out, why = {}, {}
    if meta["mode"] == "guilds":
        ratio = cfg["guild_ratio"]
        seq = [g for g, k in zip(ROLES, ratio) for _ in range(k)]
        for i, cid in enumerate(cells):
            out[cid] = seq[i % len(seq)]
            why[cid] = "assigned guild (control mode)"
        return out, why
    scar, scar_why = scarcity(run)
    if meta["explore_left"] > 0:
        scar = {g: 1.0 for g in ROLES}
    order = cells[:]
    rng.shuffle(order)
    assigned = {g: 0 for g in ROLES}
    quota = len(cells) / 4.0
    for cid in order:
        st = run.cell_state(cid)
        p = propensity(st) if meta["mode"] != "unified" else {g: 0.25 for g in ROLES}
        tot = sum(math.sqrt(v) for v in p.values())
        p = {g: math.sqrt(v) / tot for g, v in p.items()}   # tempered: need on the board can outvote habit
        best, best_score = None, -1
        for g in ROLES:
            t1, t2 = ROLE_TRAITS[g]
            trait = (st["traits"][t1] + st["traits"][t2]) / 2.0
            score = p[g] * scar[g] / (1.0 + assigned[g] / quota)
            score *= (1.0 + 0.5 * (trait - 0.5)) * (1.0 + rng.uniform(-0.02, 0.02))
            if score > best_score:
                best, best_score = g, score
        out[cid] = best
        assigned[best] += 1
        why[cid] = "your record in this role %.0f%%; need on the board: %s" % (
            100 * p[best], scar_why[best] if meta["explore_left"] == 0 else "exploration round")
    return out, why


def build_trunk(run):
    cfg = run.cfg
    act = sorted(run.entries("active"), key=lambda e: (-run.value(e), -e["round"], e["id"]))
    _pin = run.meta.get("lead_master")
    masters = sorted([e for e in act if e["title"].upper().startswith("MASTER")],
                     key=lambda e: (0 if e["id"] == _pin else 1, -e["round"], -int(e.get("gain") or 0), e["id"]))
    if masters:   # the newest master document always leads the trunk (two in one round: the higher gain)
        act = [masters[0]] + [e for e in act if e["id"] != masters[0]["id"]]
    kept = act[:cfg["trunk_keep"]]
    opens = run.meta.get("open_questions", [])[:cfg["trunk_open"]]
    lines = ["# Trunk - gate %s %s, after round %d" % (run.gate_id(), run.gate[1], run.meta["round"]), "",
             "The swarm's shared canon: the %d most valuable accepted entries, rebuilt every round, plus "
             "%d open slots. Everything else accepted is on the whiteboard." % (cfg["trunk_keep"], cfg["trunk_open"]), "",
             "## Kept"]
    lines += [entry_line(e) for e in kept] or ["(nothing accepted yet)"]
    lines += ["", "## Open slots"]
    lines += ["- " + q for q in opens] or ["- (none recorded - find the weakest point of the kept lines)"]
    P = run.meta.get("pathways") or []
    if P:
        lines += ["", "## Pathways to the outcome (a dead pathway is not a dead idea)"]
        lines += ["- %d %s: %s%s" % (x["id"], x["state"].upper(), x["text"], (" (" + x["why"] + ")") if x.get("why") else "") for x in P]
        lines += ["If you can see another way to reach the same outcome (a different mechanism, an indirect route, a "
                  "combination from another field, a new hypothesis that can be tested), submit it as a candidate whose "
                  "title starts with PATHWAY. Say what kills it if it is wrong. Do not repeat a dead pathway unless you "
                  "remove what killed it. Label every claim you rely on as one of: " + EVIDENCE_CLASSES + ". A limit of "
                  "today's parts, cost or practice is a limit of method; only a law of nature closes a pathway for good."]
    canon = run.entries("canon")
    if canon:
        lines += ["", "## Canon from earlier gates (settled; full text in gates/)"]
        canon = sorted(canon, key=lambda e: (-run.value(e), -e["round"], e["id"]))
        lines += [entry_line(e, with_statement=False) + "  (%s)" % e["gate"] for e in canon[:30]]
        if len(canon) > 30:
            lines += ["- and %d more, listed in the gates/ canon files" % (len(canon) - 30)]
    write_text(run.root / "trunk.md", "\n".join(lines) + "\n")
    return [e["id"] for e in kept]


def guild_elites(run, cid, role, limit=5):
    lo = run.meta["round"] - 3
    pool = [e for e in run.entries(["active", "canon"]) if e.get("role") == role and e["cell"] != cid and e["round"] >= lo]
    return sorted(pool, key=lambda e: -e.get("gain", 0))[:limit]


def cmd_plan(a):
    run = Run(a.run)
    meta, cfg = run.meta, run.cfg
    if meta["phase"] != "plan":
        die("run is in phase '%s'. Run `status` to see the next action." % meta["phase"])
    _p = purpose_last(meta)
    if _p and any(v["verdict"] == "not met" for v in _p["verdicts"]) and not _p.get("owner"):
        die("the purpose test of %s, round %d, has a pillar that is not met and the owner has not decided. No round may "
            "be planned. Record the owner's answer with `purpose RUN --owner-says \"...\"`, or `close RUN \"reason\"`."
            % (_p["gate"], _p["round"]))
    charter_now = (run.root / "charter.md").read_text(encoding="utf-8")
    if hashlib.sha256(charter_now.encode("utf-8")).hexdigest()[:16] != meta["charter_sha"]:
        die("charter.md changed since it was framed. Restore it, or record the change with "
            "`frame RUN --amend \"reason\"`.")
    meta["round"] += 1
    meta["gate_round"] += 1
    rnd = meta["round"]
    rdir = run.rdir()
    rng = random.Random(meta["seed"] * 7919 + rnd)
    roles, why = assign_roles(run)
    kept_ids = build_trunk(run)
    trunk = (run.root / "trunk.md").read_text(encoding="utf-8")
    charter = charter_body(run)
    gid, gname, ggoal = run.gate
    mode = meta["mode"]
    share_trunk = mode in ("full", "no-board", "unified", "guilds")
    share_board = mode in ("full", "unified", "siloed", "guilds")
    personal = mode != "unified"
    act = sorted(run.entries("active"), key=lambda e: (-run.value(e), e["id"]))
    others = [e for e in act if e["id"] not in kept_ids]
    notes = [n for n in run.board["notes"] if n["round"] >= rnd - 2]
    lab = meta["lab"].get(gid, [])
    plan = {"round": rnd, "gate": gid, "roles": roles, "alias": {}, "slot": {}}
    opens = meta.get("open_questions", [])[:cfg["trunk_open"]]
    if not opens:   # first round of a gate: no open questions yet, so deal out the visible lab checks
        opens = ["(lab check %s) %s" % (c["id"], c["check"]) for c in meta["lab"].get(gid, [])]
    slot_order = run.cells()
    rng.shuffle(slot_order)
    for i, c in enumerate(slot_order):
        plan["slot"][c] = (i % len(opens)) if opens else None
    # Gates that end in one artifact (design, build, hardening file, package) need one cell per round
    # to merge the accepted findings into a single master document; otherwise the board fills with
    # correct fragments that disagree with each other and no check is ever fully met.
    master_k = None
    if gid in MASTER_GATES and meta["gate_round"] >= 2 and share_trunk and len(slot_order) >= 3:
        master_k = len(opens)
        opens = list(opens) + [
            "(master document) This gate ends in ONE consistent %s, not a set of findings. Copy the newest "
            "accepted entry whose title starts with MASTER (if there is none, start one) into your work folder. "
            "Merge every accepted entry of this gate into it, section by section, so that it answers every lab "
            "check in one place. Where two entries disagree, keep the one with the stronger evidence, name both "
            "ids and say why. Leave nothing as 'see entry X': carry the numbers in. Submit the complete new "
            "document as one candidate whose title starts with MASTER, with the document itself as a file in "
            "your work folder and the previous master named under `challenges`. Then close as many of the trunk's "
            "open slots as you can directly in the master: the other cells work on them in separate copies, and a "
            "repair that is not in the master does not count at the gate. Say in your note which slots you closed." % MASTER_GATES[gid]
            + (" At this gate the master is a folder: build `package/` in your work folder with an index file at its "
               "top, copy in every file the package needs (code, data, documents) so that nothing points outside "
               "it, and prove it by copying the folder to an empty directory and running its documented command "
               "there. Keep internal run details out of it: no cell names, no round numbers, no check lists."
               if gid == "G7" else "")
            + (" At this gate the master is the model itself: one script named `model.py` in your work folder "
               "(or one written model where nothing can be executed) with a short report of what it predicts. "
               "Fold in every accepted change, keep a switch or a test that reproduces the numbers of each entry "
               "you merged, and let every loss, cost, benchmark and threshold appear once, so that no second "
               "value can survive in another copy. The model must answer away from its reference case too: say "
               "what range of inputs it is valid for and make it refuse or flag a run outside that range."
               if gid == "G2" else "")
            + (" At this gate the master is the model with its proof: `model.py` in your work folder, repaired "
               "wherever a test at this gate showed it wrong, and `ledger.md` beside it. The ledger has one row "
               "per prediction tested: the measurement and its source, the model's value, the ratio, the "
               "tolerance set beforehand, and pass or fail. Start from the model the last gate left (named in "
               "the charter or the canon). Never tune the model to a measurement and then count that same "
               "measurement as a pass: say which rows were used to repair and which were held out."
               if gid == "G3" else "")]
        tries = sorted([e for e in run.board["entries"].values()
                        if e.get("gate") == gid and str(e.get("title", "")).upper().startswith("MASTER")],
                       key=lambda e: (-e["round"], e["id"]))
        lead = [e for e in tries if e["status"] in ("active", "canon")]
        # Two masters can be accepted in one round with equal gain. The referee or scorer names the one
        # that leads; the orchestrator records it with `lead RUN ID` and it wins the tie here and in the exam.
        _pin = meta.get("lead_master")
        lead = sorted(lead, key=lambda e: (0 if e["id"] == _pin else 1, -e["round"], -int(e.get("gain") or 0), e["id"]))[:1]
        failed = bool(tries and tries[0]["status"] not in ("active", "canon"))
        if lead:
            # Name the repairs made since the leading master. Without this list the merging cell has to
            # find them on the board, misses some, and the master keeps faults the swarm already fixed.
            # A master written in round r was built in parallel with every other entry of round r, so
            # those are not in it even when their ids are lower than the master's (seen in run 2, gate 2:
            # the any-distance layers of the same round were never listed and two merges skipped them).
            since = sorted([e for e in run.entries("active") if e.get("gate") == gid and e["id"] != lead[0]["id"]
                            and (e["id"] > lead[0]["id"] or e.get("round", 0) >= lead[0].get("round", 0))
                            and not e["title"].upper().startswith("MASTER")],
                           key=lambda e: e["id"])[:24]
            opens[-1] += (" The leading master is %s (files under `%s`)." % (
                lead[0]["id"], (lead[0].get("evidence") or {}).get("path") or "-"))
            if since:
                opens[-1] += (" Accepted since then and NOT yet in it, to be applied in this order: " + "; ".join(
                    "%s %s (`%s`)" % (e["id"], e["title"][:70], (e.get("evidence") or {}).get("path") or "-")
                    for e in since) + ". Most are full copies of the master with a few files changed: diff each "
                    "against the leading master, apply only the changed files, and after EACH one re-run the "
                    "master's own check before applying the next, so a collision is found where it starts. "
                    "Regenerate anything the master quotes from its own check output (counts, transcripts) "
                    "last, from a real run, never by hand. Entries whose files are a separate layer or block "
                    "(not a copy of the master) must be built INTO the master's own sheets, not left beside it.")
            if meta.get("deferred_at") == rnd - 1 and meta.get("deferred_why"):
                opens[-1] += (" The gate review was put off last round for this reason, which is the first repair "
                              "to make: \"%s\"" % str(meta["deferred_why"])[:600])
        if failed:
            t = tries[0]
            opens[-1] += (" The last merge attempt (%s, files under `%s`) was not accepted. The referee said: \"%s\". "
                          "Start from the leading master, take from that attempt only what the referee did not "
                          "fault, and do not repeat the named mistakes." % (
                              t["id"], (t.get("evidence") or {}).get("path") or "-",
                              str(t.get("reason", "")).replace("\n", " ")[:500]))
        plan["slot"][slot_order[0]] = len(opens) - 1
        # The merge is the one job the gate cannot pass without. When the last merge failed, or the review
        # was put off because the master was not ready, give the same job to a second cell.
        if (failed or meta.get("deferred_at") == rnd - 1) and len(slot_order) >= 6:
            plan["slot"][slot_order[1]] = len(opens) - 1
    for cid in run.cells():
        st = run.cell_state(cid)
        role = roles[cid]
        alias = "w%04x" % rng.randrange(16 ** 4)
        while alias in plan["alias"].values():
            alias = "w%04x" % rng.randrange(16 ** 4)
        plan["alias"][cid] = alias
        work = "bench/r%03d/%s" % (rnd, alias)
        (run.root / work).mkdir(parents=True, exist_ok=True)
        out_path = "rounds/r%03d/out/%s.json" % (rnd, cid)
        last_wins = [run.board["entries"][i] for i in st["accepted"] if run.board["entries"][i]["round"] == rnd - 1]
        elites = guild_elites(run, cid, dominant(st))
        genome = run.genome(cid)
        L = []
        L += ["# Cell %s - round %d - gate %s %s" % (cid, rnd, gid, gname), "",
              "You are one cell in a swarm of %d cells working on one idea. Every cell started from this "
              "same text. What you become depends on what you do and what the referee accepts." % meta["cells"],
              "Run folder (all paths below are relative to it): %s" % run.root.resolve(), "",
              "## Charter (shared, fixed)", "", charter, "",
              "## Gate goal: %s %s" % (gid, gname), "", ggoal, ""]
        if lab:
            L += ["Lab checks you can see (the referee and the gate use others you cannot see):"]
            L += ["- %s: %s" % (c["id"], c["check"]) for c in lab] + [""]
        L += ["## Your role this round", "", ROLE_TEXT[role], "", "Why this role: %s." % why[cid], ""]
        if meta["explore_left"] > 0:
            L += ["EXPLORATION ROUND. The swarm has stalled. Do not extend the kept lines of the trunk. "
                  "Attack an open slot, or propose something that contradicts a kept line and test it.", ""]
        if personal:
            L += ["## Your genome (private - no other cell reads it)", ""]
            L += ["%d. %s  (from %s)" % (i + 1, g["line"], g["from"]) for i, g in enumerate(genome)] or [
                "(empty - you have not earned any lines yet)"]
            L += ["", "Your entries accepted last round:"]
            L += [entry_line(e) for e in last_wins] or ["- none"]
            L += ["Recent accepted work by cells in your line of work:"]
            L += [entry_line(e) for e in elites] or ["- none"]
            citable = list(dict.fromkeys(st["accepted"][-12:] + [e["id"] for e in elites]))
            L += ["Ids a genome line may name: %s" % (", ".join(citable) if citable else "none yet, so your genome stays empty this round"), ""]
        if share_trunk:
            L += ["## Shared trunk", "", trunk.split("\n", 2)[2].strip(), ""]
        if share_board:
            L += ["## Whiteboard", "", "Other active entries (full text: board/entries/<id>.md):"]
            L += [entry_line(e, with_statement=False) for e in others[:60]] or ["- none"]
            L += ["", "Notes left by cells in the last two rounds:"]
            L += ["- r%d %s: %s" % (n["round"], n["role"], n["text"]) for n in notes[-40:]] or ["- none"]
            L += [""]
        crowd = crowd_runs(run)
        if crowd:
            L += ["## Crowd bench", "",
                  "Simulated-population runs made for this idea (each folder has feed.json, rounds/*/stats.json, "
                  "feed.html and report/report.md):"] + crowd + [
                  "They show how a modelled population reacted. Use them to find objections, adoption risks and "
                  "hypotheses, and cite them with evidence type `crowd`. They are forecasts, not measurements. "
                  "To ask for a new run, start your note with `CROWD REQUEST:` followed by the question and the "
                  "event to test.", ""]
        if share_trunk and plan["slot"][cid] is not None:
            k = plan["slot"][cid]
            L += ["## Your open slot this round", "",
                  "Open slot %d of %d is yours first: %s" % (k + 1, len(opens), opens[k]),
                  "The other cells were given the other slots, so that the swarm does not spend a round answering "
                  "one question %d times. Work on a different slot only if yours is already closed by an entry on "
                  "the board, and say so in your note." % meta["cells"], ""]
            if master_k is not None and k != master_k:
                L += ["Another cell is merging the master %s this round. If your work changes the leading master, "
                      "change as few files as the repair needs, and write `CHANGES.txt` at the top of your work "
                      "folder: one line per file you added, changed or removed, as a path inside the master, with "
                      "three words on why. The merging cell applies your repair from that list; a repair it cannot "
                      "apply cleanly is lost at the gate." % MASTER_GATES[gid], ""]
                if gid in ("G2", "G3"):
                    L += ["Do not submit a whole model of your own this round. Send your change as one function or "
                          "one replaced block with its own test, and name the model entry it applies to. A second "
                          "complete model is a duplicate, however good it is.", ""]
        L += ["## Orders", ""]
        step = 1
        if personal:
            L += ["%d. Rewrite your genome first: at most %d lines. Each line is a working method or lesson "
                  "you earned, and must name the accepted entry it comes from, using only the ids listed "
                  "under 'Ids a genome line may name' (a line naming any other id is deleted). Keep, replace or drop old lines. Do not restate the "
                  "trunk; the genome holds what is yours, not what everyone already has. Then let it steer "
                  "how you work this round." % (step, cfg["genome_max"])]
            step += 1
        L += ["%d. Do the role's work on the bench. Your work folder is `%s`. Put every script, input "
              "and raw output there. Doing beats reading: a result you produced outranks a result you "
              "read about. The bench is shared: this machine has %d processor core(s) and every other cell "
              "is running at the same time. Size each run to finish in about %d seconds (coarser grid, "
              "fewer samples, vectorised or compiled inner loops), run one job at a time, never start "
              "jobs in the background, and state the resolution you used so a referee can repeat it "
              "in the same time. A finer run is worth it only when a coarse one cannot decide the question." % (
                  step, work, os.cpu_count() or 1, cfg.get("run_seconds", 120)),
              "%d. Submit at most %d candidates and one note. A candidate without evidence the referee can "
              "check will be rejected. A negative result is a valid candidate. To change something another cell "
              "built (a model script, a table, a design file), copy it into your work folder, change the copy "
              "and submit the complete new version, naming the entry it replaces under `challenges`. A patch "
              "that leaves the original untouched does not change the swarm's answer." % (step + 1, cfg["max_candidates"]),
              "%d. Write your submission as JSON to `%s` (this exact absolute path; a file written anywhere else is not collected) in exactly this shape:" % (step + 2, str((run.root / out_path).resolve())), "",
              "```json",
              json.dumps({
                  "cell": cid, "round": rnd, "role": role,
                  "genome": [{"line": "method or lesson", "from": "E0000"}],
                  "read": ["ids of entries you actually used"],
                  "candidates": [{
                      "kind": HOME_KIND[role], "title": "under 12 words",
                      "statement": "the finding, method, law or forecast in 1-4 sentences, with numbers",
                      "evidence": {"type": "run | derived | source | crowd | human", "path": work + "/...",
                                   "how_to_check": "the exact command, calculation or source that reproduces it"},
                      "builds_on": ["E0000"], "challenges": []}],
                  "note": "one line for the other cells: what to try next, or what failed"}, indent=1),
              "```", "",
              "Evidence types: `run` = executed here and re-runnable; `derived` = a calculation or proof "
              "the referee can re-check; `source` = an external source the referee can open; `crowd` = "
              "taken from a simulated-population run in bench/crowd/ (a forecast: it can support a probe, a "
              "forecast or a risk finding, never a law); `human` = needs a physical test or a person (it will "
              "be queued, not accepted).",
              "kind is one of: data, probe, law, forecast.", "",
              "Rules: do not read `locked/`, `rounds/*/referee/` or other cells' folders. Do not edit any "
              "file outside your work folder and your submission file. If the idea or a step would cause "
              "serious harm, say so in your note and stop. Reply to the orchestrator with one line only: "
              "what you submitted, in 25 words at most. Everything else belongs in the submission file."]
        write_text(rdir / "packets" / (cid + ".md"), "\n".join(L) + "\n")
        st["roles"].append(role)
        run.save_cell(cid, st)
    write_json(rdir / "plan.json", plan)
    (rdir / "out").mkdir(parents=True, exist_ok=True)
    census = {g: sum(1 for r in roles.values() if r == g) for g in ROLES}
    meta["phase"] = "dispatch"
    run.log("round %d planned: %s%s" % (rnd, census, " (exploration)" if meta["explore_left"] > 0 else ""))
    run.save()
    print("Round %d planned (gate %s %s, round %d of at most %d in this gate)." % (
        rnd, gid, gname, meta["gate_round"], cfg["rounds_per_gate_max"]))
    print("Roles: " + "  ".join("%s %d" % (g, census[g]) for g in ROLES))
    print("DISPATCH one fresh subagent per packet, all in parallel:")
    for cid in run.cells():
        print("  %s  ->  %s" % (rdir / "packets" / (cid + ".md"), rdir / "out" / (cid + ".json")))
    print("NEXT: when the cells have finished, run `collect`.")


# --------------------------------------------------------------------------- collect


def new_id(run):
    eid = "E%04d" % run.meta["next_id"]
    run.meta["next_id"] += 1
    return eid


def clean_genome(run, cid, proposed, problems):
    cfg = run.cfg
    st = run.cell_state(cid)
    old = {norm(g["line"]): g for g in run.genome(cid)}
    allowed = set(st["accepted"]) | {e["id"] for e in guild_elites(run, cid, dominant(st), limit=50)}
    trunk_lines = [e["statement"] for e in run.entries("active")]
    out = []
    for g in proposed if isinstance(proposed, list) else []:
        if not isinstance(g, dict) or not g.get("line"):
            continue
        line, src = str(g["line"]).strip(), str(g.get("from", "")).strip()
        if norm(line) in old:
            out.append(old[norm(line)])
            continue
        if src not in allowed:
            problems.append("GENOME_UNEARNED")
            continue
        if any(similarity(line, t) >= cfg["sim_threshold"] for t in trunk_lines):
            problems.append("GENOME_RESTATES")
            continue
        out.append({"line": line[:400], "from": src})
    if len(out) > cfg["genome_max"]:
        problems.append("%s genome cut to %d lines" % (cid, cfg["genome_max"]))
        out = out[:cfg["genome_max"]]
    return out


def cmd_collect(a):
    run = Run(a.run)
    meta, cfg = run.meta, run.cfg
    if meta["phase"] != "dispatch":
        die("run is in phase '%s'. Run `status` to see the next action." % meta["phase"])
    rnd, rdir = meta["round"], run.rdir()
    plan = read_json(rdir / "plan.json")
    problems, pending, missing = [], [], []
    existing = [(e["id"], e["statement"]) for e in run.entries(["active", "canon"])]
    personal = meta["mode"] != "unified"
    jobs = [(cid, rdir / "out" / (cid + ".json"), plan["roles"][cid], False) for cid in run.cells()]
    for item in meta.get("late", []):       # cells that answered after the previous collect
        ldir = run.rdir(item["round"])
        lpath = ldir / "out" / (item["cell"] + ".json")
        lplan = read_json(ldir / "plan.json", default={})
        if lpath.exists() and lplan.get("gate") == run.gate_id():
            jobs.append((item["cell"], lpath, lplan["roles"][item["cell"]], True))
            problems.append("late submission from %s (round %d) added to this round" % (item["cell"], item["round"]))
    for cid, path, role, late in jobs:
        st = run.cell_state(cid)
        sub = None
        if path.exists():
            try:
                sub = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                problems.append("%s submission is not valid JSON (%s)" % (cid, exc))
        if not isinstance(sub, dict):
            if not late:
                missing.append(cid)
                st["idle"] += 1
                run.save_cell(cid, st)
            continue
        if personal and not late:
            write_json(run.root / "cells" / cid / "genome.json", clean_genome(run, cid, sub.get("genome"), problems))
        note = str(sub.get("note", "")).strip()
        if note:
            run.board["notes"].append({"round": rnd, "role": role, "text": note[:300]})
            if note.upper().startswith("CROWD REQUEST"):
                problems.append("REQUEST from a cell - " + note[:300])
        cands = sub.get("candidates") or []
        if len(cands) > cfg["max_candidates"]:
            problems.append("%s sent %d candidates; kept the first %d" % (cid, len(cands), cfg["max_candidates"]))
        for c in cands[:cfg["max_candidates"]]:
            if not isinstance(c, dict) or not c.get("statement") or not c.get("title"):
                problems.append("%s candidate dropped (no title or statement)" % cid)
                continue
            ev = c.get("evidence") if isinstance(c.get("evidence"), dict) else {}
            kind = c.get("kind") if c.get("kind") in KINDS else HOME_KIND[role]
            e = {"id": new_id(run), "kind": kind, "title": str(c["title"])[:120],
                 "statement": str(c["statement"])[:1200],
                 "evidence": {"type": ev.get("type") if ev.get("type") in EVIDENCE else "source",
                              "path": str(ev.get("path", ""))[:300], "how_to_check": str(ev.get("how_to_check", ""))[:600]},
                 "builds_on": [i for i in c.get("builds_on", []) if i in run.board["entries"]],
                 "challenges": [i for i in c.get("challenges", []) if i in run.board["entries"]],
                 "cell": cid, "role": role, "round": rnd, "gate": run.gate_id(), "status": "pending"}
            twin, best = None, 0.0
            for oid, text in existing + [(p["id"], p["statement"]) for p in pending]:
                s = similarity(e["statement"], text)
                if s > best:
                    twin, best = oid, s
            if best >= 0.95:
                e["status"], e["reason"] = "rejected", "duplicate of %s" % twin
            elif best >= cfg["sim_threshold"]:
                e["flag"] = "possible duplicate of %s (similarity %.2f)" % (twin, best)
            if e["evidence"]["type"] == "human":
                e["status"], e["reason"] = "queued", "needs a person or a physical test"
                with open(run.root / "needs_human.md", "a", encoding="utf-8") as fh:
                    fh.write("- [ ] %s (r%d, %s) %s - %s\n  How: %s\n" % (
                        e["id"], rnd, run.gate_id(), e["title"], e["statement"], e["evidence"]["how_to_check"]))
            run.board["entries"][e["id"]] = e
            if e["status"] == "pending":
                pending.append(e)
        st["idle"] = 0
        run.save_cell(cid, st)
    meta["late"] = [{"round": rnd, "cell": c} for c in missing]
    run.board["notes"] = [n for n in run.board["notes"] if n["round"] >= rnd - 6]
    # referee packets
    ref_dir = rdir / "referee"
    ref_dir.mkdir(parents=True, exist_ok=True)
    gid, gname, ggoal = run.gate
    locked = lock_read(run.root / "locked" / (gid + ".lock"))
    charter = charter_body(run)
    trunk = (run.root / "trunk.md").read_text(encoding="utf-8")
    # even batches: 17 candidates become 9 + 8, not 8 + 8 + 1 (a referee for one entry costs a full subagent)
    nb = max(1, -(-len(pending) // (cfg["referee_batch"] + cfg["referee_batch"] // 4)))
    size = -(-len(pending) // nb) if pending else 1
    batches = [pending[i:i + size] for i in range(0, len(pending), size)] or [[]]
    strict = gid in ("G3", "G5")
    for k, batch in enumerate(batches, 1):
        L = ["# Referee packet %d of %d - round %d - gate %s %s" % (k, len(batches), rnd, gid, gname), "",
             "You are the referee. You did not write these candidates and you do not know who did. "
             "Your job is to let the bench decide, not your taste.",
             "Run folder (paths are relative to it): %s" % run.root.resolve(), "",
             "## Charter", "", charter, "", "## Gate goal", "", ggoal, "",
             "## Shared trunk", "", trunk.split("\n", 2)[2].strip(), "",
             "## Validation checks (cells never see these; do not quote them in anything cells will read)", ""]
        L += ["- %s: %s%s" % (c["id"], c["check"], ("  How: " + c["how"]) if c.get("how") else "") for c in locked["validation"]]
        L += ["", "## Candidates", ""]
        for e in batch:
            L += ["### %s  [%s]  %s" % (e["id"], e["kind"], e["title"]), e["statement"],
                  "Evidence (%s): %s" % (e["evidence"]["type"], e["evidence"]["path"] or "-"),
                  "How to check: %s" % (e["evidence"]["how_to_check"] or "-"),
                  "Builds on: %s   Challenges: %s" % (", ".join(e["builds_on"]) or "-", ", ".join(e["challenges"]) or "-")]
            if e.get("flag"):
                L += ["Screen: " + e["flag"]]
            L += [""]
        if not batch:
            L += ["(no candidates this round)", ""]
        L += ["## What to do", "",
              "For each candidate:",
              "1. reproduced - re-run the command, redo the calculation, or open the source. true only if "
              "you got the same result yourself. If you could not check it, it is false.",
              "2. redundant_with - the id of an active entry that already says this, or null.",
              "3. gain - 0 none; 1 marginal; 2 it moves a validation check, closes an open slot, or "
              "refutes an active entry; 3 major. Judge gain against the validation checks and the gate "
              "goal, not against how impressive it sounds.",
              "4. kills - ids of active entries this candidate refutes or replaces (only if reproduced).",
              "5. reason - one sentence that starts with what you ran or opened and one number you got yourself "
              "(for example: 'Re-ran hold.py: 0.37 mm rms, as claimed; ...'). A verdict without a number of your own "
              "is treated as not reproduced.",
              "Also do one check the author did not: change one input (a seed, a mass, a delay, a tolerance) or "
              "recompute one figure a different way. If the claim does not survive it, say so and lower the gain. "
              "Expect to find something: in a healthy round some candidates score 0 or 1. A candidate that "
              "restates, re-packages or only tidies what the board already holds scores 1 at most."]
        if gid in MASTER_GATES:
            L += ["Exception: a candidate whose title starts with MASTER is the gate's single merged document, and "
                  "merging is its job. If you accept two MASTER candidates in this batch, say in the note of the "
                  "better one \"LEAD: this master should lead\" and why in one line (the orchestrator records it "
                  "with `lead`). It was built while this round's other candidates were being written, so it "
                  "cannot contain them; do not count those against it. Judge it against the previous accepted master "
                  "(or against having none): sample five accepted entries from earlier rounds of this gate and check "
                  "their numbers are carried in, look for statements that contradict each other or the entries, and "
                  "run what it says can be run. Gain 2 if it is a step forward: it carries more than the previous "
                  "master, runs, and adds no new contradiction. Gain 3 if it also settles a disagreement between "
                  "entries. It then replaces the previous master (put that id under kills). List in your reason what "
                  "is still missing or in conflict; that is the next merge's work, not a reason to reject. Score it "
                  "below 2 only if it is worse than the previous master, does not run, or misstates accepted "
                  "content, and say which."]
        if strict:
            L += ["At this gate a law or forecast backed only by a source (reading) cannot score gain above 1. "
                  "It needs something executed or derived."]
        if any(e["evidence"]["type"] == "crowd" for e in batch):
            L += ["Evidence of type `crowd` comes from a simulated population. Check that the cited run and "
                  "message ids say what the candidate claims. It can support a probe, a forecast or a risk "
                  "finding with gain 2 at most. It cannot support a law, and it never shows what real people did."]
        out_file = str((run.root / ("rounds/r%03d/referee/verdicts-%d.json" % (rnd, k))).resolve())
        shape = {"verdicts": [{"id": "E0000", "reproduced": True, "redundant_with": None, "gain": 2, "kills": [], "reason": "..."}]}
        L += ["", "Write your result as JSON to `%s` in exactly this shape:" % out_file, "", "```json",
              json.dumps(shape, indent=1), "```", "",
              "Do not edit any other file. Re-run scripts on a copy in /tmp, never in place, and one at a time (the machine is shared; a run that would take more than a few minutes may be repeated at a coarser setting, which you then state), so bench outputs are not "
              "overwritten. Reply to the orchestrator with one line of 25 words at most."]
        write_text(ref_dir / ("packet-%d.md" % k), "\n".join(L) + "\n")
    write_json(ref_dir / "batches.json", {"n": len(batches), "ids": [[e["id"] for e in b] for b in batches]})
    meta["phase"] = "referee"
    nu, nr = problems.count("GENOME_UNEARNED"), problems.count("GENOME_RESTATES")
    problems = [p for p in problems if not p.startswith("GENOME_")]
    if nu:
        problems.append("%d genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)" % nu)
    if nr:
        problems.append("%d genome lines dropped for restating the shared board" % nr)
    meta["_round_problems"] = problems + (["no submission from: " + ", ".join(missing)] if missing else [])
    run.log("round %d collected: %d candidates pending, %d cells silent" % (rnd, len(pending), len(missing)))
    run.save()
    print("Collected round %d: %d candidates for the referee, %d cells sent nothing." % (rnd, len(pending), len(missing)))
    for p in meta["_round_problems"]:
        print("  note: " + p)
    print("DISPATCH one fresh subagent per referee packet (not a cell from this round):")
    for k in range(1, len(batches) + 1):
        print("  %s  ->  %s" % (ref_dir / ("packet-%d.md" % k), ref_dir / ("verdicts-%d.json" % k)))
    print("NEXT: when the referees have finished, run `settle`.")


# --------------------------------------------------------------------------- settle


def retire(run, e, reason):
    e["status"], e["retired_round"], e["reason"] = "retired", run.meta["round"], reason
    write_entry_file(run, e)


def prune(run):
    cfg, rnd = run.cfg, run.meta["round"]
    retired = []
    for kind, cap in cfg["caps"].items():
        act = sorted(run.entries("active", kind), key=lambda e: (run.value(e), e["id"]))
        extra = len(act) - cap
        for e in act:
            if extra <= 0:
                break
            if e["round"] == rnd:      # one-round grace for new discoveries
                continue
            retire(run, e, "pruned: over the cap of %d active %ss and lowest in value" % (cap, kind))
            retired.append(e["id"])
            extra -= 1
    for e in run.entries("active"):
        if e["kind"] in ("data", "probe") and rnd - e["round"] >= cfg["stale_after"] and run.refs(e["id"]) == 0:
            retire(run, e, "pruned: nothing has built on it for %d rounds" % cfg["stale_after"])
            retired.append(e["id"])
    return retired


def cmd_settle(a):
    run = Run(a.run)
    meta, cfg = run.meta, run.cfg
    if meta["phase"] != "referee":
        die("run is in phase '%s'. Run `status` to see the next action." % meta["phase"])
    rnd, rdir = meta["round"], run.rdir()
    batches = read_json(rdir / "referee" / "batches.json")
    verdicts, validation, openq = {}, None, None
    for k in range(1, batches["n"] + 1):
        path = rdir / "referee" / ("verdicts-%d.json" % k)
        if not path.exists():
            die("referee result missing: %s. Dispatch that referee packet (again) first." % path)
        v = read_json(path)
        for item in v.get("verdicts", []):
            if isinstance(item, dict) and item.get("id"):
                if item.get("reproduced") is True and not re.search(r"\d", str(item.get("reason", ""))):
                    item["reproduced"] = False   # no number of the referee's own: not reproduced
                    item["reason"] = "(no number from the referee's own run) " + str(item.get("reason", ""))
                verdicts[item["id"]] = item
        if k == 1:
            validation, openq = v.get("validation"), v.get("open_questions")
    accepted, rejected, killed = [], [], []
    credit, misses = {}, {}
    for e in run.entries("pending"):
        if e["round"] != rnd:
            continue
        v = verdicts.get(e["id"])
        if not v:
            e["status"], e["reason"] = "rejected", "no referee verdict"
            rejected.append(e["id"])
            continue
        try:
            gain = max(0, min(3, int(v.get("gain", 0))))
        except (TypeError, ValueError):
            gain = 0
        crowd_law = e["evidence"]["type"] == "crowd" and e["kind"] == "law"
        if e["evidence"]["type"] == "crowd":
            gain = min(gain, 2)
        if crowd_law:
            gain = 0
        e["gain"], e["reason"] = gain, str(v.get("reason", ""))[:400]
        if crowd_law:
            e["reason"] = "a simulated crowd cannot establish a law. " + e["reason"]
        twin = v.get("redundant_with")
        if v.get("reproduced") is True and not twin and gain >= cfg["accept_gain_min"]:
            e["status"] = "active"
            accepted.append(e["id"])
            credit.setdefault(e["cell"], []).append(e)
            for kid in v.get("kills", []) or []:
                t = run.board["entries"].get(kid)
                if t and t["status"] == "active" and kid != e["id"]:
                    retire(run, t, "refuted or replaced by %s" % e["id"])
                    killed.append(kid)
        else:
            e["status"] = "rejected"
            misses.setdefault(e["cell"], []).append(e["role"])
            if v.get("reproduced") is not True:
                e["reason"] = "not reproduced. " + e["reason"]
            elif twin:
                e["reason"] = "redundant with %s. %s" % (twin, e["reason"])
            rejected.append(e["id"])
        write_entry_file(run, e)
    # cells learn from what was accepted (wins decay, so a specialty must keep being earned)
    for cid in run.cells():
        st = run.cell_state(cid)
        for g in ROLES:
            st["wins"][g] = round(st["wins"][g] * 0.9, 4)
        for t in TRAITS:
            st["traits"][t] = round(st["traits"][t] + 0.01 * (0.5 - st["traits"][t]), 4)
        if meta["mode"] != "unified":
            for g in misses.get(cid, []):   # a rejected attempt loosens the hold of that role
                st["wins"][g] = round(max(-0.6, st["wins"][g] - 0.5), 4)
            for e in credit.get(cid, []):
                st["wins"][e["role"]] = round(st["wins"][e["role"]] + e["gain"], 4)
                st["accepted"].append(e["id"])
                for t in ROLE_TRAITS[e["role"]]:
                    st["traits"][t] = round(min(1.0, st["traits"][t] + 0.05 * e["gain"] / 3.0), 4)
        run.save_cell(cid, st)
    pruned = prune(run)
    build_trunk(run)
    meta["_settle"] = {"accepted": accepted, "rejected": rejected, "killed": killed, "pruned": pruned}
    gid, gname, ggoal = run.gate
    locked = lock_read(run.root / "locked" / (gid + ".lock"))
    act = sorted(run.entries("active"), key=lambda e: (-run.value(e), -e["round"], e["id"]))
    L = ["# Scorer packet - round %d - gate %s %s" % (rnd, gid, gname), "",
         "You are the scorer. You are not a cell and you did not referee this round. You see the whole board "
         "as it stands after this round's verdicts.",
         "Run folder (paths are relative to it): %s" % run.root.resolve(), "",
         "## Charter", "", charter_body(run), "", "## Gate goal", "", ggoal, "",
         "## Validation checks (cells never see these; do not quote them in anything cells will read)", ""]
    L += ["- %s: %s%s" % (c["id"], c["check"], ("  How: " + c["how"]) if c.get("how") else "") for c in locked["validation"]]
    L += ["", "## Active entries (%d). Full text and evidence: board/entries/<id>.md" % len(act), ""]
    L += [entry_line(e) for e in act] or ["(none)"]
    if gid in MASTER_GATES and run.meta.get("lead_master") in run.board["entries"] \
            and run.board["entries"][run.meta["lead_master"]].get("status") == "active":
        L += ["", "Where two MASTER entries of the same round are active, the leading one is %s: score that one."
              % run.meta["lead_master"]]
    if gid in MASTER_GATES:
        L += ["", "This gate ends in one %s. Entries whose title starts with MASTER are attempts at it; the newest "
              "accepted one is the swarm's current answer. Score a check 1 only when that single document meets it "
              "with numbers carried in, 0.5 when the board meets it but only across separate entries or entries "
              "that disagree with each other, 0 otherwise. If there is no master yet, no check scores above 0.5. "
              "Score each check on its content even when no master exists yet (0 if the board does not address it, 0.5 if it does). Do not spend an open question on asking for a master document: the script already gives that job to one cell each round. Each open question names one piece of missing or contradictory content, so that four cells can work on four different gaps." % MASTER_GATES[gid]]
    canon = run.entries("canon")
    if canon:
        L += ["", "Canon from earlier gates is in gates/*-canon.md and counts as known."]
    L += ["", "## What to do", "",
          "1. Score the swarm's current answer (the active entries, plus canon) against every validation check: "
          "1 met with evidence you checked, 0.5 partly, 0 not met. Open the entry files and re-run evidence "
          "where a score depends on it.",
          "2. Write up to %d open questions that tell the cells where the answer is weakest. Make them "
          "different from each other, since each goes to different cells. Use your own words and do not "
          "reveal the checks. Keep each one under 600 characters and complete in itself: a cell sees only "
          "its own question." % cfg["trunk_open"], "",
          "Write JSON to `%s` in exactly this shape:" % str((run.root / ("rounds/r%03d/referee/score.json" % rnd)).resolve()), "", "```json",
          json.dumps({"validation": {c["id"]: 0.5 for c in locked["validation"]},
                      "reran": [{"entry": "E0000", "what": "command or calculation", "got": "one number you got"}],
                      "open_questions": ["..."]}, indent=1),
          "```", "",
          "`reran` must list at least three things you ran or recomputed yourself this round, each with a number "
          "(fewer only if the board has fewer than three entries with something to run). A score file without them "
          "is refused: a score read off entry titles measures how well the cells write titles.", "", "```",
          "```", "", "Do not edit any other file. Re-run scripts on a copy in /tmp, never in place, and one at a time (the machine is shared; a run that would take more than a few minutes may be repeated at a coarser setting, which you then state), so bench outputs are not "
              "overwritten. Reply to the orchestrator with one line of 25 words at most."]
    write_text(rdir / "referee" / "score-packet.md", "\n".join(L) + "\n")
    meta["phase"] = "score"
    run.log("round %d verdicts applied: +%d accepted, %d rejected, %d retired" % (
        rnd, len(accepted), len(rejected), len(pruned) + len(killed)))
    run.save()
    print("Verdicts applied: accepted %d, rejected %d, refuted %d, pruned %d." % (len(accepted), len(rejected), len(killed), len(pruned)))
    print("DISPATCH one fresh subagent as scorer:")
    print("  %s  ->  %s" % (rdir / "referee" / "score-packet.md", rdir / "referee" / "score.json"))
    print("NEXT: when the scorer has finished, run `score`.")


def cmd_score(a):
    run = Run(a.run)
    meta, cfg = run.meta, run.cfg
    if meta["phase"] != "score":
        die("run is in phase '%s'. Run `status` to see the next action." % meta["phase"])
    rnd, rdir = meta["round"], run.rdir()
    path = rdir / "referee" / "score.json"
    if not path.exists():
        die("scorer result missing: %s. Dispatch the scorer packet (again) first." % path)
    v = read_json(path)
    validation, openq = v.get("validation"), v.get("open_questions")
    reran = [r for r in (v.get("reran") or []) if isinstance(r, dict) and re.search(r"\d", str(r.get("got", "")))]
    runnable = sum(1 for e in run.entries("active") if e["evidence"].get("type") in ("run", "derived"))
    if len(reran) < min(3, runnable) and not getattr(a, "accept_thin", False):
        die("the scorer re-ran %d thing(s); %d needed. Dispatch the scorer packet again (a stronger model if this "
            "repeats), or pass --accept-thin to take the score as it is." % (len(reran), min(3, runnable)))
    t = meta.pop("_settle", {"accepted": [], "rejected": [], "killed": [], "pruned": []})
    accepted, rejected, killed, pruned = t["accepted"], t["rejected"], t["killed"], t["pruned"]
    score = None
    if isinstance(validation, dict) and validation:
        vals = []
        for x in validation.values():
            try:
                vals.append(max(0.0, min(1.0, float(x))))
            except (TypeError, ValueError):
                vals.append(0.0)
        score = round(100.0 * sum(vals) / len(vals), 1)
    elif meta["history"]:
        score = meta["history"][-1].get("score")
    if isinstance(openq, list) and openq:
        meta["open_questions"] = [str(q)[:OPENQ_MAX] for q in openq[:cfg["trunk_open"]]]
    build_trunk(run)
    plan = read_json(rdir / "plan.json")
    census = {g: sum(1 for r in plan["roles"].values() if r == g) for g in ROLES}
    meta["history"].append({"round": rnd, "gate": run.gate_id(), "roles": census, "accepted": len(accepted),
                            "rejected": len(rejected), "retired": len(pruned) + len(killed), "score": score,
                            "explore": meta["explore_left"] > 0})
    if meta["explore_left"] > 0:
        meta["explore_left"] -= 1
    recent = [h for h in meta["history"] if h["gate"] == run.gate_id()][-cfg["plateau_rounds"]:]
    stalled = len(recent) == cfg["plateau_rounds"] and all(h["accepted"] == 0 for h in recent)
    if stalled and meta["explore_left"] == 0 and not recent[-1]["explore"]:
        meta["explore_left"] = cfg["explore_rounds"]
    due = None
    if score is not None and score >= cfg["gate_ready_score"] and meta["gate_round"] >= cfg["gate_min_rounds"]:
        due = "validation score %.0f is at or above %d" % (score, cfg["gate_ready_score"])
    elif meta["gate_round"] >= cfg["rounds_per_gate_max"]:
        due = "the round budget for this gate (%d) is spent" % cfg["rounds_per_gate_max"]
    problems = meta.pop("_round_problems", [])
    S = ["# Round %d - gate %s %s" % (rnd, run.gate_id(), run.gate[1]), "",
         "Roles: " + ", ".join("%s %d" % (g, census[g]) for g in ROLES),
         "Accepted %d, rejected %d, refuted %d, pruned %d. Active entries: %d." % (
             len(accepted), len(rejected), len(killed), len(pruned), len(run.entries("active"))),
         "Validation score: %s" % ("%.0f / 100" % score if score is not None else "not scored yet"), ""]
    if accepted:
        S += ["Accepted:"] + [entry_line(run.board["entries"][i], with_statement=False) + "  (gain %d)" % run.board["entries"][i]["gain"] for i in accepted] + [""]
    if killed:
        S += ["Refuted or replaced: " + ", ".join(killed), ""]
    if meta["open_questions"]:
        S += ["Open questions:"] + ["- " + q for q in meta["open_questions"]] + [""]
    if problems:
        S += ["Problems:"] + ["- " + p for p in problems] + [""]
    if meta["explore_left"] > 0 and stalled:
        S += ["Stalled: nothing accepted for %d rounds. The next %d rounds are exploration rounds." % (
            cfg["plateau_rounds"], cfg["explore_rounds"]), ""]
    if due:
        S += ["GATE REVIEW DUE: %s." % due, ""]
    write_text(rdir / "summary.md", "\n".join(S))
    meta["phase"] = "gate" if due else "plan"
    run.log("round %d settled: +%d accepted, %d rejected, %d retired, score %s%s" % (
        rnd, len(accepted), len(rejected), len(pruned) + len(killed), score, " - GATE DUE" if due else ""))
    run.save()
    print("\n".join(S))
    print("NEXT: " + ("`gate --open` (run the sealed review)" if due else "`plan` (next round)"))


# --------------------------------------------------------------------------- gate


def cmd_gate(a):
    run = Run(a.run)
    meta, cfg = run.meta, run.cfg
    gid, gname, ggoal = run.gate
    if a.force and meta["phase"] == "plan":
        meta["phase"] = "gate"
        run.log("gate review forced by the orchestrator")
        run.save()
    if getattr(a, "defer", None):
        if meta["phase"] != "gate":
            die("nothing to defer: no gate review is due (phase '%s')." % meta["phase"])
        meta["phase"] = "plan"
        meta["deferred_at"] = meta["round"]
        meta["deferred_why"] = a.defer
        run.log("gate review deferred by the orchestrator: " + a.defer)
        run.save()
        print("Gate review deferred. The sealed checks stay unopened.")
        print("NEXT: `plan` (one more round), then the review comes due again when the score allows.")
        return
    if getattr(a, "carry", None):
        # Owner decision (or the 10-minute timer): the gate is not passed, its board is frozen and the
        # open risks travel into the next gate, where they must be closed.
        if meta["phase"] not in ("plan", "gate"):
            die("a gate can be carried forward only between rounds (phase 'plan' or 'gate'), not in phase '%s'." % meta["phase"])
        if meta["gate"] + 1 >= len(GATES):
            die("the last gate cannot be carried forward: there is no later gate to close its risks in.")
        logtext = (run.root / "log.md").read_text(encoding="utf-8")
        tries = re.findall(r"gate %s review (\d+): (PASSED|FAILED|KILLED) \((\d+)/(\d+)\)" % gid, logtext)
        build_trunk(run)
        canon = []
        for e in sorted(run.entries("active"), key=lambda e: (-run.value(e), -e["round"], e["id"])):
            e["status"] = "canon"
            canon.append(e)
            write_entry_file(run, e)
        C = ["# Canon of gate %s %s" % (gid, gname), "", "NOT PASSED, carried forward by owner decision.", "",
             "Exam results: " + ("; ".join("review %s: %s of %s" % (n, k, t) for n, _, k, t in tries) or "no review held") + ".", "",
             "Open risks carried into the next gate (each must be closed there or listed in the final package):"]
        C += ["- " + r for r in a.carry] + [""]
        for e in canon:
            C += ["## %s [%s] %s" % (e["id"], e["kind"], e["title"]), e["statement"],
                  "Evidence (%s): %s" % (e["evidence"]["type"], e["evidence"]["path"] or "-"), ""]
        write_text(run.root / "gates" / (gid + "-canon.md"), "\n".join(C))
        meta.setdefault("carried", []).append({"gate": gid, "round": meta["round"], "risks": list(a.carry)})
        meta["open_questions"], meta["gate_fails"], meta["gate_round"], meta["explore_left"] = [], 0, 0, 0
        meta["gate"] += 1
        meta["phase"] = "frame"
        run.log("gate %s CARRIED FORWARD by owner decision with %d open risks" % (gid, len(a.carry)))
        append_note(run, "learnings.md", LEARNINGS_HEAD,
                    "[gates] %s carried forward after %d exam(s) with %d open risks" % (gid, len(tries), len(a.carry)))
        run.save()
        build_trunk(run)
        ngid, ngname, nggoal = run.gate
        print("Gate %s CARRIED FORWARD (not passed). %d entries frozen as canon, %d open risks listed in gates/%s-canon.md."
              % (gid, len(canon), len(a.carry), gid))
        print("Next gate: %s %s - %s" % (ngid, ngname, nggoal))
        print("NEXT: add one line to charter.md naming the leading master and these open risks, write the %s checks "
              "(at least one check per open risk), `seal`, then `frame --amend \"carried %s forward\"`." % (ngid, gid))
        return
    if meta["phase"] != "gate":
        die("no gate review is due (phase '%s'). Use --force to review early from phase 'plan'." % meta["phase"])
    lock = run.root / "locked" / (gid + ".lock")
    if a.open:
        if meta["gate_fails"] >= 2:
            die("this gate has failed twice on the same sealed checks. They are spent. Write fresh "
                "checks, `seal` them, then open the gate again.")
        sealed = lock_read(lock)["sealed"]
        need = math.ceil(cfg["gate_pass_fraction"] * len(sealed))
        root = str(run.root.resolve())
        active = [e for e in run.board["entries"].values() if e["status"] == "active"]
        active.sort(key=lambda e: (-(e.get("gain") or 0), e["id"]))
        write_text(run.root / "gates" / (gid + "-active.md"),
                   "# Active entries under review at gate %s (%d)\n\n%s\n" % (
                       gid, len(active), "\n".join(entry_line(e) for e in active)))
        earlier = sorted(p.name for p in (run.root / "gates").glob("G*-canon.md"))
        report = "%s/gates/%s-examiner.md" % (root, gid)
        oldrep = run.root / "gates" / (gid + "-examiner.md")   # keep the report of an earlier try, so a wait loop never reads its RESULT line
        if oldrep.exists():
            k = 1
            while (run.root / "gates" / ("%s-examiner-try%d.md" % (gid, k))).exists():
                k += 1
            oldrep.rename(run.root / "gates" / ("%s-examiner-try%d.md" % (gid, k)))
        P = ["# Examiner packet - gate %s %s" % (gid, gname), "",
             "You are the examiner for a sealed gate review. You are not a cell, a referee or a scorer "
             "of this run. Run folder: %s" % root, "",
             "Goal of the gate: " + ggoal, "",
             "Read `charter.md`, %s`gates/%s-active.md` (every entry under review now). The full text and "
             "evidence of each entry is in `board/entries/<id>.md`, and the scripts they cite are under "
             "`bench/`. Re-run scripts on a copy in /tmp, never in place, one at a time; the machine has "
             "%d processor core(s)." % (
                 ("the canon of earlier gates (%s) and " % ", ".join("`gates/%s`" % n for n in earlier)) if earlier else "",
                 gid, os.cpu_count() or 1), "",
             ] + ((lambda ms: ["This gate ends in one %s. The artifact under review is the newest accepted MASTER entry: "
                               "%s, files under `%s`. Judge that single artifact against every check; the other entries "
                               "are supporting evidence only, and something that exists only in another entry does not "
                               "count as being in it." % (MASTER_GATES[gid], ms[0]["id"],
                                                         (ms[0].get("evidence") or {}).get("path") or "-"), ""]
                              if ms else ["This gate ends in one %s, but no MASTER entry has been accepted; say so and judge "
                                          "the entries as they stand." % MASTER_GATES[gid], ""])(
                 sorted([e for e in active if str(e.get("title", "")).upper().startswith("MASTER")],
                        key=lambda e: (0 if e["id"] == meta.get("lead_master") else 1, -e["round"],
                                       -int(e.get("gain") or 0), e["id"]))) if gid in MASTER_GATES else []) + [
             "## Sealed checks", "",
             "%d of %d must pass, and no kill criterion in the charter may be met." % (need, len(sealed)), ""]
        for c in sealed:
            P.append("- %s: %s%s%s" % (c["id"], c["check"], ("  How: " + c["how"]) if c.get("how") else "",
                                      ("  Pass if: " + c["pass_if"]) if c.get("pass_if") else ""))
        P += ["", "For each sealed check: test it yourself (run the scripts, recompute independently, or open "
              "the source), then mark PASS or FAIL with a one or two sentence reason and the numbers you got. "
              "A check you could not test counts as FAIL. Then check every kill criterion in the charter and "
              "state for each whether it is met. Write the report to `%s`, ending with one line in exactly "
              "this form: RESULT passed=<K> total=<N> killed=<yes|no>. Reply to the orchestrator with that "
              "one line only." % report, ""]
        packet = run.root / "gates" / (gid + "-examiner-packet.md")
        write_text(packet, "\n".join(P))
        print("Sealed review - gate %s %s: %d sealed checks, %d must pass." % (gid, gname, len(sealed), need))
        print("Examiner packet written (do not read it; the checks stay out of your context):")
        print("  %s  ->  %s" % (packet.resolve(), report))
        print("DISPATCH it to ONE fresh subagent (not a cell, not a referee of this gate) with the usual one-line prompt.")
        print("NEXT: `gate --passed K --total N --report FILE` (add --killed if a kill criterion was met).")
        return
    if a.passed is None or a.total is None:
        die("use --open, or record a result with --passed K --total N")
    if a.killed:
        _p = purpose_last(meta)
        _P = meta.get("pathways") or []
        if _p and _p["verdicts"][0]["verdict"] == "met" and _p["verdicts"][2]["verdict"] == "met" \
                and not (_P and all(x["state"] == "dead by law" for x in _P)) and not getattr(a, "owner_says", None):
            die("this idea holds pillars 1 and 3, and not every pathway is dead by a law of nature. A kill criterion met by "
                "one method ends that pathway, not the idea: mark it with `pathway RUN --dead N --kind method|law --why ...`, "
                "record the gate result without --killed, and turn the run to other pathways. If the owner himself said to "
                "stop, add --owner-says \"his words\".")
    ok = (not a.killed) and a.total > 0 and (a.passed / a.total) >= cfg["gate_pass_fraction"]
    report = ""
    if a.report and Path(a.report).exists():
        report = Path(a.report).read_text(encoding="utf-8")
    stamp = "PASSED" if ok else ("KILLED" if a.killed else "FAILED")
    head = "# Gate %s %s - %s\n\nSealed checks passed: %d of %d. Round %d. %s\n\n" % (
        gid, gname, stamp, a.passed, a.total, meta["round"], now())
    n = len(list((run.root / "gates").glob(gid + "-review-*.md"))) + 1
    write_text(run.root / "gates" / ("%s-review-%d.md" % (gid, n)), head + report)
    run.log("gate %s review %d: %s (%d/%d)" % (gid, n, stamp, a.passed, a.total))
    trend = " ".join("-" if h["score"] is None else "%.0f" % h["score"] for h in meta["history"][-6:])
    append_note(run, "learnings.md", LEARNINGS_HEAD,
                "[gates] %s review %d: %s, sealed %d of %d, %d rounds in this gate, last validation scores %s | "
                "biggest reason: TODO write it now, from the examiner report"
                % (gid, n, stamp, a.passed, a.total, meta["gate_round"], trend or "-"))
    if a.killed:
        meta["phase"] = "done"
        meta["outcome"] = "killed at %s" % gid
        run.save()
        print("Gate %s: a kill criterion was met. The run is closed. Write the finding up; a clear no is a result." % gid)
        return
    if not ok:
        meta["gate_fails"] += 1
        meta["phase"] = "plan"
        meta["gate_round"] = max(0, min(meta["gate_round"], cfg["rounds_per_gate_max"] - 6))
        run.save()
        print("Gate %s FAILED (%d of %d). Put the weak areas into open questions in your own words "
              "(never the check text): `openq RUN \"...\"`." % (gid, a.passed, a.total))
        if meta["gate_fails"] >= 2:
            print("Second failure on these checks: they are spent. Write and `seal` fresh ones before the next review.")
        print("NEXT: `plan`")
        return
    build_trunk(run)
    canon = []
    for e in sorted(run.entries("active"), key=lambda e: (-run.value(e), -e["round"], e["id"])):
        e["status"] = "canon"       # every entry that survived to the gate is frozen; none is dropped
        canon.append(e)
        write_entry_file(run, e)
    C = ["# Canon of gate %s %s" % (gid, gname), "", "Sealed checks passed: %d of %d." % (a.passed, a.total), ""]
    for e in canon:
        C += ["## %s [%s] %s" % (e["id"], e["kind"], e["title"]), e["statement"],
              "Evidence (%s): %s" % (e["evidence"]["type"], e["evidence"]["path"] or "-"), ""]
    write_text(run.root / "gates" / (gid + "-canon.md"), "\n".join(C))
    meta["open_questions"], meta["gate_fails"], meta["gate_round"], meta["explore_left"] = [], 0, 0, 0
    if meta["gate"] + 1 >= len(GATES):
        meta["phase"] = "done"
        meta["outcome"] = "production package gate passed"
        run.save()
        build_trunk(run)
        print("Gate %s PASSED. All gates are closed. Assemble the production package from gates/*-canon.md, write the final report, then run `film` and make the explainer film (film/FILM.md)." % gid)
        return
    meta["gate"] += 1
    meta["phase"] = "frame"
    run.save()
    build_trunk(run)
    ngid, ngname, nggoal = run.gate
    print("Gate %s PASSED. %d entries frozen as canon." % (gid, len(canon)))
    print("Next gate: %s %s - %s" % (ngid, ngname, nggoal))
    print("FIRST: judge the idea on the three pillars as it stands now and record it: `purpose RUN \"met: why\" "
          "\"open: why\" \"not met: why\"`. The three lines open the gate report. `frame` refuses without them.")
    print("NEXT: write the %s checks file (lab, validation, sealed), `seal` it, then `frame`. If you edit charter.md "
          "for the new gate (the leading master, carried risks), use `frame --amend \"why\"`: plain `frame` refuses a changed charter." % ngid)


def cmd_openq(a):
    run = Run(a.run)
    # A cut question loses its last sentence, which is usually the instruction (seen: "submit it as MASTER"
    # was cut off and the round's packets had to be repaired by hand). Refuse, change nothing.
    too_long = [(i + 1, len(q)) for i, q in enumerate(a.questions) if len(q) > OPENQ_MAX]
    if too_long:
        die("question %s too long (limit %d characters): %s. Nothing was changed. Shorten and run `openq` again."
            % ("is" if len(too_long) == 1 else "s are", OPENQ_MAX,
               ", ".join("number %d has %d" % t for t in too_long)))
    new = list(a.questions)
    if getattr(a, "add", False):   # keep the scorer's questions and put these in front of them
        new = new + [q for q in run.meta.get("open_questions", []) if q not in new]
    dropped = max(0, len(new) - run.cfg["trunk_open"])
    run.meta["open_questions"] = new[:run.cfg["trunk_open"]]
    run.save()
    build_trunk(run)
    print("Open questions set (%d)." % len(run.meta["open_questions"]))
    if not getattr(a, "add", False):
        print("  note: these REPLACE the scorer's questions from the last round. Use --add to keep those too.")
    if dropped:
        print("  note: %d question(s) did not fit; a round carries at most %d." % (dropped, run.cfg["trunk_open"]))


# --------------------------------------------------------------------------- film


def num_words(n):
    """A whole number as it is spoken: 616 -> 'six hundred and sixteen'."""
    ones = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    tens = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()
    n = int(n)
    if n < 20:
        return ones[n]
    if n < 100:
        return tens[n // 10] + ("-" + ones[n % 10] if n % 10 else "")
    if n < 1000:
        return ones[n // 100] + " hundred" + (" and " + num_words(n % 100) if n % 100 else "")
    return num_words(n // 1000) + " thousand" + ((" and " if n % 1000 < 100 else " ") + num_words(n % 1000) if n % 1000 else "")


def film_facts(run):
    """What the ready scenes of the film show, taken from the run folder alone."""
    meta = run.meta
    ent = list(run.board["entries"].values())
    roles = {g: [] for g in ROLES}
    rows = []
    for cid in run.cells():
        st = run.cell_state(cid)
        rows.append({"dom": dominant(st), "n": len(st["accepted"]), "text": norm(" ".join(g["line"] for g in run.genome(cid)))})
        if st["accepted"]:
            roles[dominant(st)].append(int(re.sub(r"\D", "", cid)))
    probe = None
    have = [r for r in rows if r["text"] and r["n"] > 0]
    if len(have) >= 6 and len({r["dom"] for r in have}) >= 2:
        hit = 0
        for r in have:
            best, best_s = None, -1.0
            for g in ROLES:
                bag = " ".join(o["text"] for o in have if o is not r and o["dom"] == g)
                if bag:
                    sa, sb = set(r["text"].split()), set(bag.split())
                    sc = len(sa & sb) / math.sqrt(max(1, len(sa)) * max(1, len(sb)))
                    if sc > best_s:
                        best, best_s = g, sc
            hit += best == r["dom"]
        probe = {"hit": hit, "n": len(have)}
    tries = {g[0]: [] for g in GATES}
    log = (run.root / "log.md").read_text(encoding="utf-8") if (run.root / "log.md").exists() else ""
    for gid, stamp, k, n in re.findall(r"gate (G\d) review \d+: (PASSED|FAILED|KILLED) \((\d+)/(\d+)\)", log):
        tries[gid].append({"passed": int(k), "total": int(n), "ok": stamp == "PASSED", "killed": stamp == "KILLED"})
    gates = []
    for gid, gname, _ in GATES:
        t = tries[gid]
        state = "open" if not t else ("passed" if t[-1]["ok"] else ("killed" if t[-1]["killed"] else "failed"))
        gates.append({"id": gid, "name": gname.capitalize(), "tries": t, "state": state})
    outcome = "passed" if all(g["state"] == "passed" for g in gates) else ("killed" if any(g["state"] == "killed" for g in gates) else "open")
    if outcome == "open" and meta.get("closed"):          # closed by decision with `close`: told as a result, not as a kill
        outcome = "closed"
    title = re.split(r"[:.,;]", meta["idea"].strip())[0].strip()
    if len(title) > 40:                                 # cut at a word, never mid-word; the film maker should still set a short title
        title = title[:41].rsplit(" ", 1)[0].rstrip(" -")
    title = title or "Idea"
    return {"idea": meta["idea"], "title": title, "slug": re.sub(r"[^A-Za-z0-9]+", "-", title).strip("-") or "run",
            "cells": meta["cells"], "cellsWord": num_words(meta["cells"]).capitalize(), "rounds": meta["round"],
            "submitted": len(ent), "kept": sum(1 for e in ent if e["status"] in ("active", "canon")),
            "rejected": sum(1 for e in ent if e["status"] == "rejected"),
            "replaced": sum(1 for e in ent if e["status"] not in ("active", "canon", "rejected", "pending", "queued")),
            "roles": roles, "probe": probe, "gates": gates, "outcome": outcome}


def film_script(f):
    """The narration of the four ready scenes, written from the facts, plus the places the orchestrator fills in."""
    cap = lambda t: t[0].upper() + t[1:]
    S = [("title.q", "REPLACE: the idea as one short question, for example: Can a thought move an object?", "title"),
         ("title.setup", "We gave that question to a think tank made of %s identical AI cells, and let it run for %s rounds." % (num_words(f["cells"]), num_words(f["rounds"])), "title"),
         ("title.plan", "This film walks through how the experiment worked, and what it found.", "title"),
         ("method.same", "Every cell started from the same instructions.", "method.a"),
         ("method.round", "In each round, a cell ran a calculation or a simulation, and wrote the result on a shared whiteboard.", "method.a"),
         ("method.referee", "Then a referee, who had not seen the work being made, ran it again.", "method.a"),
         ("method.kept", "If the numbers came out the same, and the result added something new, it stayed.", "method.a"),
         ("method.out", "If not, it was thrown out.", "method.a"),
         ("method.count", "Over the whole run, the cells submitted %s pieces of work." % num_words(f["submitted"]), "method.b"),
         ("method.keptn", "%s were kept." % cap(num_words(f["kept"])), "method.b"),
         ("roles.nobody", "Nobody gave the cells jobs.", "roles"),
         ("roles.drift", "Each one drifted toward the kind of work it kept winning at.", "roles")]
    ph = {"EXP": ("%s had become experimenters", "one had become an experimenter"),
          "MICRO": ("%s had become probe makers, who look for weak points", "one had become a probe maker, who looks for weak points"),
          "THEO": ("%s wrote the theory", "one wrote the theory"), "PRED": ("%s made forecasts", "one made forecasts")}
    parts = [(ph[g][0] % num_words(len(f["roles"][g])) if len(f["roles"][g]) > 1 else ph[g][1]) for g in ROLES if f["roles"][g]]
    if parts:
        S.append(("roles.end", "By the end, " + (", ".join(parts[:-1]) + ", and " + parts[-1] if len(parts) > 1 else parts[0]) + ".", "roles"))
    else:
        S.append(("roles.end", "By the end, no cell had settled into one kind of work.", "roles"))
    S += [("gates.seven", "The idea had to pass seven gates.", "gates.a"),
          ("gates.names", "First the ground, meaning what is already known. Then a model, a proof, a design, a build, a hardening stage, and a production package.", "gates.a"),
          ("gates.exam", "Each gate ended with an exam the cells had never seen.", "gates.b")]
    retried = [g for g in f["gates"] if len(g["tries"]) > 1 and not g["tries"][0]["ok"]]
    if retried:
        S.append(("gates.fail", "%s failed on the first try." % ("One gate" if len(retried) == 1 else cap(num_words(len(retried))) + " gates"), "gates.b"))
        if all(g["state"] == "passed" for g in retried):
            S.append(("gates.retry", "The cells went back to work, and passed on %s." % ("the second" if all(len(g["tries"]) == 2 for g in retried) else "a later try"), "gates.b"))
    npass = sum(1 for g in f["gates"] if g["state"] == "passed")
    S.append(("gates.end", {"passed": "In the end, all seven gates passed.",
                            "killed": "At gate %s, the idea met a stop condition set at the start, and the run ended there." % num_words(npass + 1),
                            "closed": "In the end, %s of the seven gates passed, and the run was closed at gate %s." % (num_words(npass), num_words(npass + 1)),
                            "open": "So far, %s of the seven gates %s passed." % (num_words(npass), "has" if npass == 1 else "have")}[f["outcome"]], "gates.b"))
    S += [("find.ask", "So, what did it find?", "find"),
          ("find.a", "REPLACE: the main finding, in one plain sentence.", "find"),
          ("find.b", "REPLACE: how it works or why, with one real number from the run.", "find"),
          ("num.intro", "REPLACE: one sentence that opens the numbers, for example: On paper, here is what it can do.", "num"),
          ("num.a", "REPLACE: first number, one sentence.", "num"),
          ("num.b", "REPLACE: second number, one sentence.", "num"),
          ("num.c", "REPLACE: third number, one sentence.", "num"),
          ("catch.intro", "Now, the catches.", "catch"),
          ("catch.a", "REPLACE: the first thing that is not proven.", "catch"),
          ("catch.b", "REPLACE: the second thing that is not proven.", "catch"),
          ("next.step", "REPLACE: the one next step, with its cost and its pass line.", "next"),
          ("close", "REPLACE: two short closing sentences, for example: Proven on paper. Not yet in the world.", "close")]
    return [{"id": i, "say": t, "grp": g} for i, t, g in S]


def cmd_film(a):
    import shutil
    run = Run(a.run)
    kit = Path(__file__).resolve().parent.parent / "film"
    dst = run.root / "film"
    if not kit.exists():
        die("the film kit folder is missing from the skill (%s)." % kit)
    dst.mkdir(exist_ok=True)
    for f in sorted(kit.iterdir()):
        if f.is_file() and f.name != "story.starter.js":
            shutil.copyfile(f, dst / f.name)                       # the kit is refreshed; the story and the script are never overwritten
    facts = film_facts(run)
    write_json(dst / "facts.json", facts)
    made = []
    if not (dst / "segs.json").exists() or a.reset:
        write_json(dst / "segs.json", film_script(facts)); made.append("segs.json")
    if not (dst / "story.js").exists() or a.reset:
        shutil.copyfile(kit / "story.starter.js", dst / "story.js"); made.append("story.js")
    run.log("film folder prepared (%s)" % (", ".join(made) or "facts refreshed"))
    print("Film folder: %s" % dst.resolve())
    print("Facts taken from the run: %d cells, %d rounds, %d submitted, %d kept, gates %s, outcome %s." % (
        facts["cells"], facts["rounds"], facts["submitted"], facts["kept"],
        " ".join("%s:%s" % (g["id"], "/".join("%d-%d" % (t["passed"], t["total"]) for t in g["tries"]) or "-") for g in facts["gates"]), facts["outcome"]))
    print("NEXT: read film/FILM.md. Fill every REPLACE in film/segs.json and film/story.js from the final report, then run "
          "`bash film/build.sh setup`, `voice`, `stills` (look at them), `render`.")


# --------------------------------------------------------------------------- status / diverge / pack


NEXT = {
    "frame": "fill charter.md, write the checks file for the current gate, `seal` it, then `frame`",
    "plan": "`plan` to start the next round",
    "dispatch": "dispatch every packet in the current round to a fresh subagent, then `collect`",
    "referee": "dispatch every referee packet to a fresh subagent, then `settle`",
    "score": "dispatch the scorer packet of the current round to a fresh subagent, then `score`",
    "gate": "`gate --open`, run the examiner, then `gate --passed K --total N --report FILE`",
    "done": "nothing to run; write the final report, then `film` and make the explainer film (film/FILM.md)",
}


def cmd_status(a):
    run = Run(a.run)
    meta = run.meta
    gid, gname, _ = run.gate
    print("Run: %s" % run.root)
    print("Idea: %s" % meta["idea"])
    print("Mode %s | %d cells | gate %s %s (%d of %d) | round %d (round %d in this gate) | phase %s" % (
        meta["mode"], meta["cells"], gid, gname, meta["gate"] + 1, len(GATES), meta["round"], meta["gate_round"], meta["phase"]))
    st = {s: len(run.entries(s)) for s in ("active", "canon", "pending", "rejected", "retired", "queued")}
    print("Entries: " + ", ".join("%s %d" % (k, v) for k, v in st.items()))
    hist = meta["history"][-6:]
    if hist:
        print("Last rounds (round: accepted / score): " + "  ".join(
            "%d: %d / %s" % (h["round"], h["accepted"], "-" if h["score"] is None else "%.0f" % h["score"]) for h in hist))
    if meta["explore_left"] > 0:
        print("Exploration rounds left: %d" % meta["explore_left"])
    if meta["phase"] == "dispatch":
        outs = len(list((run.rdir() / "out").glob("c*.json")))
        print("Submissions in: %d of %d" % (outs, meta["cells"]))
    if meta["phase"] == "done":
        print("Outcome: %s" % meta.get("outcome", "-"))
    _p = purpose_last(meta)
    if _p:
        print("Purpose test (%s, round %d): %s%s" % (_p["gate"], _p["round"], "; ".join(
            "pillar %d %s" % (v["rule"], v["verdict"]) for v in _p["verdicts"]),
            "" if not any(v["verdict"] == "not met" for v in _p["verdicts"]) else
            (" | owner: " + _p["owner"][:80] if _p.get("owner") else " | WAITING for the owner's decision")))
    else:
        print("Purpose test: not recorded yet (`purpose RUN ...`).")
    _P = meta.get("pathways") or []
    if _P:
        print("Pathways: %d recorded, %s" % (len(_P), ", ".join("%d %s" % (sum(1 for x in _P if x["state"] == st), st)
                                                                for st in PATHWAY_STATES if any(x["state"] == st for x in _P))))
    behind = meta.get("round", 0) - meta.get("handover_round", -99)
    if meta["phase"] != "done" and behind >= 1:
        print("HANDOVER is %s: run `handover` now (it must be rewritten after every score and gate result)." % (
            "missing" if behind > 90 else "%d round(s) old" % behind))
    print("NEXT: " + NEXT[meta["phase"]])



def _tail(path, n):
    """Last n non-empty lines of a text file, or a dash when the file is missing."""
    if not path.exists():
        return ["-"]
    lines = [l for l in path.read_text(encoding="utf-8", errors="replace").split("\n") if l.strip()]
    return lines[-n:] or ["-"]


def cmd_handover(a):
    """Write RUN/HANDOVER.md and RUN/RESUME_PROMPT.txt: everything a session with an empty context
    needs to carry the run on. Overwritten on every call, so it always describes the present."""
    import contextlib
    import io
    run = Run(a.run)
    meta = run.meta
    root = run.root.resolve()
    script = Path(__file__).resolve()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cmd_status(a)
    rd = run.rdir()
    missing = []
    if rd.exists():
        if meta["phase"] == "dispatch":
            have = {f.stem for f in (rd / "out").glob("c*.json")}
            for f in sorted((rd / "packets").glob("c*.md")):
                if f.stem not in have:
                    missing.append("cell %s: packet %s -> out/%s.json" % (f.stem, f, f.stem))
        ref = rd / "referee"
        if meta["phase"] == "referee" and ref.exists():
            for f in sorted(ref.glob("packet-*.md")):
                v = ref / f.name.replace("packet-", "verdicts-").replace(".md", ".json")
                if not v.exists():
                    missing.append("referee: packet %s -> %s" % (f, v.name))
            sp = ref / "score-packet.md"
            if sp.exists() and not (ref / "score.json").exists():
                missing.append("scorer: packet %s -> score.json" % sp)
    gates_dir = root / "gates"
    for f in sorted(gates_dir.glob("G*-examiner-packet.md")) if gates_dir.exists() else []:
        rep = gates_dir / f.name.replace("-packet", "")
        if f.name.startswith(run.gate[0]) and not rep.exists() and meta["phase"] not in ("done",):
            missing.append("examiner (only if a review is open): packet %s -> %s" % (f, rep.name))
    gate_files = sorted(p.name for p in gates_dir.glob("G*-canon.md")) if gates_dir.exists() else []
    orders = root / "standing_orders.md"
    L = ["# HANDOVER - Thinktank Cell Swarm run", "",
         "Written %s by `handover`. This file replaces the conversation: a session that has read it needs nothing else from the chat." % now(), "",
         "## 1. How to resume (do these in order, without asking the user)", "",
         "1. Load the `thinktank-cell-swarm` skill. You are the orchestrator: you dispatch and report, you never write or judge a candidate.",
         "2. Run folder: `%s`. Script: `python3 %s <command> %s`." % (root, script, root),
         "3. Run `status`. If it disagrees with section 2 below, `status` is right: the run moved on after this file was written.",
         "4. Read section 3 (standing orders) and follow every line. They are the user's instructions for this run and outrank the skill's defaults.",
         "5. Section 5 lists the agents that were running. Wait a few minutes for them to report; resume a silent one by sending a message to its id; dispatch a packet again only if its output file is still missing after that.",
         "6. Schedule the 15-minute self-check into this session (section 6 holds its text), then continue with section 7.",
         "7. After every `score`, every gate result and before ending any turn with work outstanding, run `handover` again with fresh --flight and --next lines.", "",
         "## 2. Where the run is", "", "```", "\n".join(l for l in buf.getvalue().rstrip().split("\n") if not l.startswith("HANDOVER is")), "```", "",
         "Gate records on disk: %s" % (", ".join(gate_files) or "none yet"), "",
         "Open questions now set for the cells:"]
    L += ["- " + q for q in meta.get("open_questions", [])] or ["- none"]
    L += ["", "## 3. Standing orders from the user (`standing_orders.md`)", ""]
    L += (orders.read_text(encoding="utf-8").rstrip().split("\n") if orders.exists()
          else ["- none recorded. Write the user's instructions for this run into `standing_orders.md`, one per line, in their words."])
    L += ["", "## 4. Output files still missing in the current round", ""]
    L += ["- " + m for m in missing] or ["- none"]
    L += ["", "## 5. In flight when this was written (agent ids, background jobs, timers)", ""]
    L += ["- " + n for n in (a.flight or [])] or ["- nothing recorded"]
    L += ["", "## 6. Self-check message to schedule again", "", (a.watchdog or
          "Swarm watchdog: read %s/HANDOVER.md, run `status`, resume stopped agents, continue the loop, run `handover`, schedule this check again in 15 minutes." % root), "",
          "## 7. Next actions, in order", ""]
    L += ["%d. %s" % (i, n) for i, n in enumerate(a.next or [], 1)] or ["1. " + NEXT[meta["phase"]]]
    # outputs: everything the work has produced so far, found on disk plus the register kept by hand
    outs = []
    masters = [e for e in run.entries("active") + run.entries("canon") if str(e.get("title", "")).upper().startswith("MASTER")]
    if masters:
        _pin = run.meta.get("lead_master")
        m = sorted(masters, key=lambda e: (1 if e["id"] == _pin else 0, e.get("round", 0), e["id"]))[-1]
        outs.append("Leading master document: %s \"%s\" (round %s), file `%s`" % (m["id"], m["title"][:90], m.get("round", "?"), (m.get("evidence") or {}).get("path") or "-"))
    if gates_dir.exists():
        for f in sorted(gates_dir.glob("G*")):
            if "packet" not in f.name and f.suffix == ".md":
                outs.append("Gate file: `gates/%s` (%d KB)" % (f.name, max(1, f.stat().st_size // 1024)))
    for name, what in (("package", "production package folder"), ("film", "explainer film folder"), ("report", "report folder")):
        d = root / name
        if d.exists():
            n = sum(1 for x in d.rglob("*") if x.is_file())
            outs.append("%s: `%s/` (%d files)" % (what.capitalize(), name, n))
    for f in sorted(root.glob("*.md")):
        if f.name not in ("HANDOVER.md",):
            outs.append("Run file: `%s` (%d KB)" % (f.name, max(1, f.stat().st_size // 1024)))
    for f in sorted(list(root.parent.glob(root.name + "*.tar*")) + list(root.glob("*.tar*")) + list(root.glob("*.zip"))):
        outs.append("Archive: `%s` (%.1f MB)" % (f, f.stat().st_size / 1e6))
    bench = root / "bench"
    if bench.exists():
        outs.append("Bench work of every round (scripts, inputs, raw results): `bench/rNNN/` for %d rounds; an accepted entry's files are at the path in its entry file under `board/entries/`" % sum(1 for x in bench.iterdir() if x.is_dir()))
    reg = root / "outputs.md"
    L += ["", "## 8. Outputs produced so far", "",
          "Nothing below is in the conversation; it is all on disk or at the place named. Do not rebuild any of it: open it.", "",
          "Found in the run folder:"] + ["- " + o for o in outs]
    L += ["", "Delivered or stored outside the run folder (`outputs.md`, kept by the orchestrator: one line per file sent to the user, document, link, note or archive, with date and where it is):"]
    L += (reg.read_text(encoding="utf-8").rstrip().split("\n") if reg.exists() else ["- none recorded. Add a line to `outputs.md` every time something is sent, published or saved outside the run folder."])
    L += ["", "## 9. Decisions taken for the user (last 15 of `decisions.md`)", ""] + _tail(root / "decisions.md", 15)
    L += ["", "## 10. Lessons of this run so far (last 25 of `learnings.md`)", ""] + _tail(root / "learnings.md", 25)
    L += ["", "## 11. Last events (`log.md`)", ""] + _tail(root / "log.md", 15)
    L += ["", "## 12. Other files to read only when needed", "",
          "- `charter.md`: the idea, bench, kill criteria and what each gate means here.",
          "- `gates/Gn-canon.md`: what each closed gate established and the open risks it carried forward.",
          "- `gates/Gn-examiner*.md`, `gates/Gn-review-*.md`: exam reports.",
          "- `rounds/rNNN/summary.md`: one page per round.",
          "- `needs_human.md`: items that need a person; never counted as proven.", ""]
    write_text(root / "HANDOVER.md", "\n".join(L))
    prompt = ("Resume the Thinktank Cell Swarm run at %s with the thinktank-cell-swarm skill. First read %s/HANDOVER.md in full "
              "and do what its section 1 says, in order. Do not ask the user anything that file answers. Run to the end as its "
              "standing orders say." % (root, root))
    write_text(root / "RESUME_PROMPT.txt", prompt + "\n")
    meta["handover_round"] = meta.get("round", 0)
    meta["handovers"] = meta.get("handovers", 0) + 1
    run.save()
    print("Handover written: %s (%d lines) and RESUME_PROMPT.txt" % (root / "HANDOVER.md", len(L)))
    print("After a context reset: read HANDOVER.md first, then `status`.")


def cmd_diverge(a):
    run = Run(a.run)
    rows = []
    for cid in run.cells():
        st = run.cell_state(cid)
        p = propensity(st)
        h = -sum(v * math.log(v) for v in p.values() if v > 0) / math.log(len(ROLES))
        text = " ".join(g["line"] for g in run.genome(cid))
        rows.append({"cell": cid, "dom": dominant(st), "spec": 1.0 - h, "p": p, "text": norm(text),
                     "n": len(st["accepted"]), "roles": st["roles"]})
    print("Differentiation after round %d" % run.meta["round"])
    print("Mean specialization (0 = identical generalists, 1 = one role only): %.2f" % (sum(r["spec"] for r in rows) / len(rows)))
    census = {g: sum(1 for r in rows if r["dom"] == g and r["n"] > 0) for g in ROLES}
    print("Earned specialties: " + "  ".join("%s %d" % (g, census[g]) for g in ROLES)
          + "  undifferentiated %d" % sum(1 for r in rows if r["n"] == 0))
    # probe: can a cell's specialty be read from its private genome alone? (leave-one-out, nearest centroid)
    have = [r for r in rows if r["text"] and r["n"] > 0]
    if len(have) >= 6 and len({r["dom"] for r in have}) >= 2:
        hit = 0
        for r in have:
            best, best_s = None, -1.0
            for g in ROLES:
                bag = " ".join(o["text"] for o in have if o is not r and o["dom"] == g)
                if not bag:
                    continue
                sa, sb = set(r["text"].split()), set(bag.split())
                s = len(sa & sb) / math.sqrt(max(1, len(sa)) * max(1, len(sb)))
                if s > best_s:
                    best, best_s = g, s
            hit += best == r["dom"]
        counts = {}
        for r in have:
            counts[r["dom"]] = counts.get(r["dom"], 0) + 1
        chance = max(counts.values()) / len(have)
        print("Genome probe: specialty recovered from the private genome alone for %d of %d cells (%.0f%%); "
              "always guessing the commonest specialty gets %.0f%%." % (hit, len(have), 100.0 * hit / len(have), 100.0 * chance))
    else:
        print("Genome probe: too few differentiated cells with genomes to test yet.")
    for r in rows:
        print("  %s  %-5s spec %.2f  wins %d  last roles %s" % (r["cell"], r["dom"] if r["n"] else "-", r["spec"], r["n"], "".join(x[0] for x in r["roles"][-12:])))


def cmd_pack(a):
    run = Run(a.run)
    out = Path(a.out) if a.out else run.root.parent / (run.root.name + "-r%03d.tar.gz" % run.meta["round"])
    light = getattr(a, "light", False)
    if light and not a.out:
        out = run.root.parent / (run.root.name + "-r%03d-records.tar.gz" % run.meta["round"])
    bench = run.root.name + "/bench"

    film = run.root.name + "/film/"
    heavy = ("node_modules", "tts", "frames", "chunks")   # film installs and render work: 900 MB in one run, rebuilt by build.sh

    def keep(ti):   # --light leaves out the cells' work folders, which can reach gigabytes at the build gates
        if not light:
            return ti
        if ti.name == bench or ti.name.startswith(bench + "/"):
            return None
        if ti.name.startswith(film) and ti.name[len(film):].split("/")[0] in heavy:
            return None
        return ti
    with tarfile.open(out, "w:gz") as tar:
        tar.add(run.root, arcname=run.root.name, filter=keep)
    if light:
        print("Packed the run records to %s (state, board, rounds, gates, package, film script and MP4; no bench folders "
              "and no film installs, so entries can be read but their scripts cannot be re-run from this archive)." % out)
    else:
        print("Packed the whole run to %s (unpack anywhere and run `status` to resume)." % out)


def main():
    ap = argparse.ArgumentParser(description="Thinktank Cell Swarm state machine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("run"); p.add_argument("--idea", required=True)
    p.add_argument("--cells", type=int, default=12); p.add_argument("--rounds", type=int, default=48, help="max rounds per gate")
    p.add_argument("--seed", type=int, default=101); p.add_argument("--mode", choices=MODES, default="full"); p.set_defaults(fn=cmd_init)
    p = sub.add_parser("seal"); p.add_argument("run"); p.add_argument("--from", dest="src", required=True)
    p.add_argument("--gate"); p.add_argument("--keep", action="store_true"); p.set_defaults(fn=cmd_seal)
    p = sub.add_parser("frame"); p.add_argument("run"); p.add_argument("--amend"); p.set_defaults(fn=cmd_frame)
    for name, fn in (("plan", cmd_plan), ("collect", cmd_collect), ("settle", cmd_settle), ("score", cmd_score), ("status", cmd_status), ("diverge", cmd_diverge)):
        p = sub.add_parser(name); p.add_argument("run"); p.set_defaults(fn=fn)
        if name == "score":
            p.add_argument("--accept-thin", action="store_true")
    p = sub.add_parser("gate"); p.add_argument("run"); p.add_argument("--owner-says", nargs="+"); p.add_argument("--open", action="store_true")
    p.add_argument("--force", action="store_true"); p.add_argument("--passed", type=int); p.add_argument("--total", type=int); p.add_argument("--defer", metavar="REASON")
    p.add_argument("--killed", action="store_true"); p.add_argument("--report")
    p.add_argument("--carry", nargs="+", metavar="RISK", help="carry the gate forward unpassed; list each open risk"); p.set_defaults(fn=cmd_gate)
    p = sub.add_parser("openq"); p.add_argument("run"); p.add_argument("questions", nargs="+")
    p.add_argument("--add", action="store_true", help="keep the scorer's open questions and add these in front"); p.set_defaults(fn=cmd_openq)
    p = sub.add_parser("learn"); p.add_argument("run"); p.add_argument("cat", choices=LEARN_CATS); p.add_argument("text", nargs="+"); p.set_defaults(fn=cmd_learn)
    p = sub.add_parser("lead"); p.add_argument("run"); p.add_argument("entry"); p.set_defaults(fn=cmd_lead)
    p = sub.add_parser("decide"); p.add_argument("run"); p.add_argument("text", nargs="+")
    p.add_argument("--auto", action="store_true", help="taken automatically after the 10-minute timer")
    p.add_argument("--who", help="who decided: user, orchestrator (default)"); p.set_defaults(fn=cmd_decide)
    p = sub.add_parser("purpose"); p.add_argument("run"); p.add_argument("verdicts", nargs="*"); p.add_argument("--owner-says", nargs="+"); p.set_defaults(fn=cmd_purpose)
    p = sub.add_parser("pathway"); p.add_argument("run"); p.add_argument("--add", nargs="+"); p.add_argument("--dead", type=int); p.add_argument("--credible", type=int); p.add_argument("--kind"); p.add_argument("--why", nargs="+"); p.set_defaults(fn=cmd_pathway)
    p = sub.add_parser("close"); p.add_argument("run"); p.add_argument("reason", nargs="+"); p.add_argument("--who"); p.add_argument("--owner-says", nargs="+"); p.set_defaults(fn=cmd_close)
    p = sub.add_parser("reopen"); p.add_argument("run"); p.set_defaults(fn=cmd_reopen)
    p = sub.add_parser("handover"); p.add_argument("run")
    p.add_argument("--flight", action="append", help="one line per agent, job or timer still running (repeatable)")
    p.add_argument("--next", action="append", help="one line per next action, in order (repeatable)")
    p.add_argument("--watchdog", help="text of the self-check message to schedule again"); p.set_defaults(fn=cmd_handover)
    p = sub.add_parser("pack"); p.add_argument("run"); p.add_argument("--out"); p.add_argument("--light", action="store_true"); p.set_defaults(fn=cmd_pack)
    p = sub.add_parser("film"); p.add_argument("run"); p.add_argument("--reset", action="store_true", help="write the starter script and story again"); p.set_defaults(fn=cmd_film)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        # The output was piped into head or tail and the reader closed early. State is written before
        # anything is printed, so nothing is lost; leave quietly instead of printing a traceback.
        try:
            sys.stdout = open(os.devnull, "w")
        except OSError:
            pass
        sys.exit(0)
