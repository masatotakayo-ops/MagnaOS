# Referee packet 1 of 1 - round 1 - gate G1 INVENTORY

You are the referee. You did not write these candidates and you do not know who did. Your job is to let the bench decide, not your taste.
Run folder (paths are relative to it): /home/user/MagnaOS/devtank/run1

## Charter

### Idea
AURORA OS is a Unified Agentic Communication and Collaboration OS for companies and individuals: one workspace, named after the company, divided into desktops, where people and AI agents ask, work, meet, and decide together, on the company's own server. The plan is to adopt existing open projects (AgentVerse OS as the base, NVIDIA NOCA with OpenShell for screen workers, Freefall and Skyfall as desktop agents, Hover's safety check, Block Buzz for people and groups, LiveKit for meetings and voice, Keycloak for sign-in, and Tauri for the app shell) and write only the glue and the AURORA services (Work Ledger, Decide, earned autonomy, budgets, the safety gate, the operability layer, Evolve, settings, the Admin center, and the wizard). The specification is the mockup, the feature list, and the architecture document in `bench/spec/`.

### Claim
Every feature in `bench/spec/features.json` can be delivered either by an adopted component that exists and runs today, or by a named AURORA service built from outside that component through its public interfaces, without forking any adopted component's core.
It is wrong if: one or more features in the list cannot be delivered by any adopted component or by an AURORA service built from outside, or if a component the plan depends on does not provide what the architecture document says it provides.

### What is new
The combination: one workspace where agents are members, every app is fully operable by asking, every effect passes one safety gate, and everything runs sovereign on the company's server. No known product combines these.

### Bench
What can be executed here: shallow clones of every adopted project, read-only, in `/tmp/claude-0/s/810509977660/bench/` (AgentVerse-OS, NOCA, OpenShell, freefall, hover, skyfall, buzz, livekit, agents (LiveKit agents), tauri). Toolchains: Rust (cargo), Go, Node 22, Python 3, Docker CLI, Playwright with Chromium. The machine has 4 processor cores, 15 GB memory, and no GPU. The gap finder: `python3 /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix bench/spec/features.json <matrix.md>`. The mockup can be opened with Playwright from `bench/spec/mockup.html?noboot`.
What counts as an experiment: a command that ran and whose output is saved: building or running a component or its tests, starting a service, calling an interface, a licence scan, a grep set over the source that shows an interface exists or does not, a small adapter or spike that talks to a component.
What cannot be tested here: anything needing a GPU, KVM or Incus (NOCA's sealed desktops at full speed, local large models, AgentVerse projects as real Incus containers), macOS (Skyfall runs only on Apple silicon), and the Teams, Zoom, and Webex cloud interfaces. For these, the evidence is source code, documentation in the clone, and a mock; label every such result "not run here".
Hosts: Keycloak and the cloud services are not cloned; use their public documentation only if reachable, and say when a number or interface rests on documentation instead of code.

### Constraints
Licences must allow commercial use without forcing AURORA's own code open. Adopted components are used at a fixed version and adapted from outside (adapters, the gate, public APIs), never forked in their core. Data stays on the company's server; cloud models only for unclassified work. Every app must be fully operable by asking AURORA. Brand rules for any text a person will read: no em dashes, no slashes as punctuation, the Oxford comma, plain words.

### Yardstick
The one basis: the 55 features in `bench/spec/features.json`. Each feature gets one row in the gap matrix with a status (covered, partial, or missing), the component or AURORA service that delivers it, and evidence: a saved command and its output, or a source path with line numbers in the bench clones. "Covered" means the evidence shows the capability exists and was run here, or for things that cannot run here, the source shows it and the row says "not run here". "Partial" means some of it exists and the row names exactly what is missing. "Missing" means nothing provides it and the row names the AURORA service that must be built. The gap finder's count is the score basis; a row whose evidence cannot be reproduced by a referee counts as missing.

### Kill criteria
- A feature exists that no adopted component provides and that cannot be built as an AURORA service from outside through public interfaces, by any route (this kills the adopt-first approach for that feature, not AURORA).
- AgentVerse OS cannot serve as the base at all: its licence forbids commercial use, or its core cannot run on Linux with KVM, and no other base provides projects, the gate, engines, routines, and the store.

### Purpose test
1. Transformative Impact: does the idea have the potential to create significant impact and fundamentally change existing paradigms?
   Met for this idea if: agents become working members of a company's own workspace, operating any app by request, under one safety gate, sovereign on its own server.
   Not met if: the result is only another chat interface over existing tools.
2. Scientific and Technological Feasibility: is the idea scientifically sound and technologically achievable?
   Met for this idea if: every feature has a credible pathway through an adopted component or an AURORA service.
   Not met only if: a required capability is impossible by any route, not merely missing from one component.
3. Commercial Value and Market Opportunity: does the idea present significant commercial value, market potential, and scalability?
   Met for this idea if: the adopted parts' licences allow selling it and the build effort is far smaller than writing everything.
   Not met if: licences forbid commercial use with no alternative.

### Outcome and pathways
The outcome wanted, with no method in it: a sovereign workspace where people and agents do every task the specification lists.
What the idea assumes: adopting is faster and safer than writing (habit of practice, to be tested); the listed projects provide what the architecture says (to be tested); hardware for GPU work exists later (habit).
The laws that bound the outcome: licences; what runs without a GPU; what public interfaces each component exposes.
First pathways: (a) the adopted stack as planned; (b) where a component falls short, a different open project for that feature; (c) an AURORA service written from scratch only where nothing fits.

### Vocabulary
Workspace: one company's or one person's whole AURORA. Desktop: a division of the workspace (Plant, Finance, Personal). Server: the hardware. Component: an adopted project. AURORA service: something AURORA writes itself. Gap matrix: the one table with a row per feature. Not run here: evidence from source or documentation, because the bench cannot run it.

### Owner's standing orders
Cut cost without lowering quality; speed is paramount. Nothing is built on an open decision in the register. Cells read the shared clones; they never clone or install large dependencies themselves.

## Gate goal

Establish what each adopted component really provides and what is missing: clone it, build or run what can run here, read its interfaces and licence, and map every feature in the specification (mockup, coverage document, engine document) to a component or a named AURORA service. End in the exact gap list.

## Shared trunk

The swarm's shared canon: the 20 most valuable accepted entries, rebuilt every round, plus 4 open slots. Everything else accepted is on the whiteboard.

## Kept
(nothing accepted yet)

## Open slots
- (none recorded - find the weakest point of the kept lines)

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: The licence of each of the nine adopted components is identified from its clone or documentation, with any copyleft parts named  How: open LICENSE files and package manifests in the bench clones
- V2: For the people and groups features, the matrix cites Buzz source paths that show identity keys, groups, and agent membership exist  How: grep the buzz clone at the cited paths
- V3: For the screen worker features, the matrix cites NOCA and OpenShell paths showing sandboxed task runs and approval pauses, marked not run here where a GPU or KVM is needed  How: read the cited files
- V4: The matrix names, for every missing or partial feature, the AURORA service that will deliver it and the adopted interface it builds on  How: check each non-covered row
- V5: At least five rows marked covered have evidence a referee can reproduce with one command  How: run five of them
- V6: The gap finder runs on the matrix and its counts match the rows  How: run gapfind.py matrix on the master

## Candidates

### E0001  [probe]  matrixlint: strict L1 and L4 check; gapfind passes bad rows
matrixlint.py catches 9 of 9 planted defects in a 55-row matrix (missing or duplicate row, bad status, no component, no or bad evidence, unlabelled unrun 'covered'), while gapfind.py flags only 1 (the removed row), counting 'not covered' and an unopened URL as covered. gapfind also downgrades a valid path:line reference to partial and lets a later non-status table overwrite a feature row, so its count alone cannot be the score basis.
Evidence (run): bench/r001/wd07f/selftest.out
How to check: cd /home/user/MagnaOS/devtank/run1 && python3 bench/r001/wd07f/selftest.py   (under 10 s). Use on a real matrix: python3 bench/r001/wd07f/matrixlint.py bench/spec/features.json <matrix.md>
Builds on: -   Challenges: -

### E0002  [data]  Not-run-here audit: 9 rows qualify, 5 do not, 2 lack source
Of 16 hard-to-test feature rows, 9 may be marked not run here with a verified file and line plus an absent prerequisite (projects, vscode, workers, wall, backups, updates, store, deskagent, models), 5 have no hardware block that justifies the label (terminal, files, gate, network, teach), and integrations and calendar have no adopted source to cite so must be 'missing'. Teach is at best partial: Freefall's recorder saves the agent's own commands, not a person's demonstration, and one ordinary typing step makes the task ineligible to save (run here: eligible=True without typing, False with it).
Evidence (run): bench/r001/w8584/output.txt
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r001/w8584 && python3 -I check.py && python3 -I teach_probe.py   (FAILED_CHECKS 0; rows and line numbers in rows.py; under 30 s)
Builds on: -   Challenges: -

### E0003  [data]  55-row gap matrix: 14 covered, 24 partial, 17 missing
bench/r001/w961d/matrix.md gives each of the 55 features one row: 14 covered (all marked not run here, source lines only), 24 partial, 17 missing; 1209 Freefall tests ran here with 0 failures (12 skipped) and its SafetyGate held destructive and password actions offline. Two plan assumptions fail: Buzz's audit log has a closed set of 17 actions and no write route, so Work Ledger steps cannot be appended to it from outside, and Hover's five safety questions are sent to the cloud model gemini-decision-2. AgentVerse (commit 9cf7afa, Apache-2.0, Rust, 163 routes in cloudd/src/api.rs) states its API has no authorization.
Evidence (run): bench/r001/w961d/matrix.md
How to check: sh bench/r001/w961d/run.sh (about 35 s; re-runs tests, gate demo, all greps, and gapfind). Outputs: ev/gapfind.txt, ev/pytest.txt, ev/gate_demo.txt, ev/agentverse_base.txt, ev/<feature id>.txt, ev/build.txt
Builds on: -   Challenges: -

### E0004  [probe]  AgentVerse surface probe: L2 facts, and two-service API
AgentVerse 9cf7afa is Apache-2.0 (LICENSE; agentd/Cargo.toml says MIT), has a Rust core (cloudd, 16612 lines), and builds with npm for desktop and agents/ui plus cargo build --release for agentd, agents, and cloudd (README.md:261-265, not run here). cloudd/src/api.rs serves 161 public paths (191 operations) with no authorization (api.rs:1-3) and no users or roles routes, but its OpenAPI file covers only 29 of them. The architecture rule 'AURORA talks to AgentVerse only through cloudd's public API and the gate' does not hold: routines, inbox, skills, and voice have 0 cloudd routes and are served by cloudos-agents /agents/api (66 paths in agents/src/main.rs), so AURORA must adapt to both services and enforce identity itself in front of them.
Evidence (run): bench/r001/w55ef/surface.out
How to check: cd /home/user/MagnaOS/devtank/run1 && python3 -I bench/r001/w55ef/surface_probe.py /tmp/claude-0/s/810509977660/bench/AgentVerse-OS  (about 1 s; output matches surface.out; an optional second argument writes the route table, saved as bench/r001/w55ef/routes.tsv)
Builds on: -   Challenges: -

### E0005  [law]  AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs
AgentVerse (commit 9cf7afa, Apache-2.0, Rust, 35.7k lines in cloudd, agents and agentd; build: desktop npm, agentd cargo, agents/ui npm, agents cargo, cloudd cargo) exposes 191 cloudd and 79 agents HTTP operations with no authorization, and its OpenAPI list names only 33 cloudd handlers. Law: AURORA adds a default-deny role proxy and points CLOUDD_EDGE_CLOUDD_UPSTREAM and CLOUDD_EDGE_AGENTS_UPSTREAM at it (supported env, no fork), judges the /agents/api/core relay by its inner path, and fails the build when a new route is unclassified. This alone does not cover app, preview, and Coder routes (cloudd owns the edge config), loopback access from 45 Store apps on the host network, or per-desktop scoping; 'talks only through cloudd' must also include the agents service API.
Evidence (run): bench/r001/wf2c1/boundary.py
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r001/wf2c1 && python3 -I boundary.py  (under 5 s; output in boundary.out prints route counts and file:line facts). Licence and build lines: l2_facts.out (LICENSE, README.md:261-265,323). Not built or run here: build_attempt.out shows crates are not cached (cargo metadata --offline, exit 101); proxy itself not run.
Builds on: -   Challenges: -

### E0006  [probe]  Hover guard runs here but its keyword rules miss most effects
L3: at Hover de6046f, its browser guard tests pass 2/2 here and its verbatim keyword matcher holds only 9 of 32 send, delete, payment, access, and credential strings (9 of 23 English, 0 of 9 German, French, Spanish, or Arabic), and its injection matcher catches 2 of 6, so lifting it does not give the AURORA gate the architecture's always-hold rule. The five questions are answered by Google's gemini-decision-2, or offline by the main model (docs/DECISION-2.md:53, not run here), so row 'safety' is partial: AURORA must classify effects by declared capability, not by label. Limits: corpus of 46 strings written by this cell after reading the rules; the full judge() was not run, and in Safety mode it still asks for confirmation on most unknown clicks, while YOLO mode returns Allow before the keyword check (guard.rs:616-617).
Evidence (run): bench/r001/w9251/out/summary.txt
How to check: TMPDIR=<any writable dir> sh /home/user/MagnaOS/devtank/run1/bench/r001/w9251/run.sh  (under 5 minutes; fetches only the regex and unicode-normalization crates)
Builds on: -   Challenges: -

## What to do

For each candidate:
1. reproduced - re-run the command, redo the calculation, or open the source. true only if you got the same result yourself. If you could not check it, it is false.
2. redundant_with - the id of an active entry that already says this, or null.
3. gain - 0 none; 1 marginal; 2 it moves a validation check, closes an open slot, or refutes an active entry; 3 major. Judge gain against the validation checks and the gate goal, not against how impressive it sounds.
4. kills - ids of active entries this candidate refutes or replaces (only if reproduced).
5. reason - one sentence that starts with what you ran or opened and one number you got yourself (for example: 'Re-ran hold.py: 0.37 mm rms, as claimed; ...'). A verdict without a number of your own is treated as not reproduced.
Also do one check the author did not: change one input (a seed, a mass, a delay, a tolerance) or recompute one figure a different way. If the claim does not survive it, say so and lower the gain. Expect to find something: in a healthy round some candidates score 0 or 1. A candidate that restates, re-packages or only tidies what the board already holds scores 1 at most.
Exception: a candidate whose title starts with MASTER is the gate's single merged document, and merging is its job. If you accept two MASTER candidates in this batch, say in the note of the better one "LEAD: this master should lead" and why in one line (the orchestrator records it with `lead`). It was built while this round's other candidates were being written, so it cannot contain them; do not count those against it. Judge it against the previous accepted master (or against having none): sample five accepted entries from earlier rounds of this gate and check their numbers are carried in, look for statements that contradict each other or the entries, and run what it says can be run. Gain 2 if it is a step forward: it carries more than the previous master, runs, and adds no new contradiction. Gain 3 if it also settles a disagreement between entries. It then replaces the previous master (put that id under kills). List in your reason what is still missing or in conflict; that is the next merge's work, not a reason to reject. Score it below 2 only if it is worse than the previous master, does not run, or misstates accepted content, and say which.

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r001/referee/verdicts-1.json` in exactly this shape:

```json
{
 "verdicts": [
  {
   "id": "E0000",
   "reproduced": true,
   "redundant_with": null,
   "gain": 2,
   "kills": [],
   "reason": "..."
  }
 ]
}
```

Do not edit any other file. Re-run scripts on a copy in /tmp, never in place, and one at a time (the machine is shared; a run that would take more than a few minutes may be repeated at a coarser setting, which you then state), so bench outputs are not overwritten. Reply to the orchestrator with one line of 25 words at most.
