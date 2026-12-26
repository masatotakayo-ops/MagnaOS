# Scorer packet - round 6 - gate G2 CONTRACTS

You are the scorer. You are not a cell and you did not referee this round. You see the whole board as it stands after this round's verdicts.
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
What can be executed here: shallow clones of every adopted project, read-only, in `/tmp/claude-0/s/810509977660/bench/` (AgentVerse-OS, NOCA, OpenShell, freefall, hover, skyfall, buzz, livekit, agents (LiveKit agents), tauri). Toolchains: Rust (cargo), Go, Node 22, Python 3, Docker CLI, Playwright with Chromium. The machine has 4 processor cores, 15 GB memory, and no GPU. The gap finder: `python3 /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix bench/spec/features.json <matrix.md> --roots /tmp/claude-0/s/810509977660/bench,/home/user/MagnaOS/devtank/run1 --reuse bench/reuse` (the --roots option lets cited clone paths count as evidence; without it every covered row looks unproven). The mockup can be opened with Playwright from `bench/spec/mockup.html?noboot`.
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

### G2 additions (26 December 2026)
- G1 passed (6 of 7). Its canon, `gates/G1-canon.md`, and the leading master E0030 (`bench/r005/` merged gap matrix) are known ground: do not redo them.
- Constitution: `bench/spec/constitution.md` (Spec Kit). Templates: `/home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/vendor/spec-kit/templates/`. Each feature gets `specs/<id>/spec.md`, `plan.md`, `tasks.md` from them.
- Code home for G2: contracts and their tests are written in your work folder as a package named `aurora_contracts` (Python 3, standard library plus pytest, so it runs here with one command); the master is the merged package. The orchestrator copies each accepted master to `/home/user/MagnaOS/aurora/` and commits it to the development branch.
- Carried facts and risks from G1: AgentVerse's own APIs have no authorization, so a deny-by-default front gate is required; AgentVerse's file API lets a dangling symlink write outside the project (must be blocked by AURORA's file adapter); the published AgentVerse release lacks most source routes, so AURORA builds it from a pinned commit; NOCA pauses before tool calls, not effects; NOCA's GPL service archives are fetched at install, not bundled; Buzz's group type refuses agents and direct messages are capped at 9 including the caller; Redis is pinned to 7.2; Buzz's voice module links GPL espeak-ng and is not used; Hover's keyword rules alone catch 9 of 32 risky actions.

## Gate goal

Write the contracts as code with tests: the job model, the event contract, the settings schema, the permission model and one adapter interface per adopted component. A contract without a test that can fail does not count.

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: The event contract lists every event in the architecture document's interface table plus meeting, message, setting, and setup events, each with a typed payload and a test that rejects a malformed payload  How: run the contract tests and compare with the architecture table
- V2: The job model encodes the seven lifecycle states from the architecture document and rejects an illegal transition (for example Asked to Done) in a test  How: run the job tests
- V3: The permission model encodes Owner, Admin, Member, Viewer, and Guest, delegated admins per desktop, and clearances, and a test shows a Viewer cannot change a workspace setting while an Owner can  How: run the permission tests
- V4: The settings schema carries key, scope (device, me, desktop, workspace), source, default, and lock, and a test shows a locked setting refuses a user change and accepts an admin change  How: run the settings tests
- V5: The adapter interface for AgentVerse sits behind a deny-by-default front gate and a test shows an unauthenticated call to a cloudd route is refused  How: run the adapter tests against a mock cloudd
- V6: For three features chosen from the gap matrix's missing rows, the spec names the reuse-first candidate considered and why it was adopted or not  How: read the specs and the cache in bench/reuse

## Active entries (3). Full text and evidence: board/entries/<id>.md

- E0033 [data] Contracts master: aurora_contracts, 95 tests, 53 of 53 breaks caught - bench/r006/w0b7a/master holds the job model, event contract, settings schema (92 settings), permission model, safety gate, and 10 adapter interfaces (49 pinned source or documentation references); `sh test.sh` on an empty copy gives 92 passed, 3 skipped, 95 passed with the clones, and 53 of 53 planted contract breaks fail the suite. The mockup emits 22 events missing from the architecture's event table, and AgentVerse's permission body accepts remember, scope, and permissions, which the adapter must refuse or a standing grant skips the gate. Limits: adapters were run against fake transports only (NOCA's own parser accepted all 6 commands); LiveKit and OpenShell message fields and Keycloak bodies are not checked.
- E0032 [probe] L3 specs for all 55 features, with a check catching 13 plants - gen.py writes spec.md, plan.md, and tasks.md (165 files, Spec Kit headings) for all 55 features from the E0030 matrix, each plan naming its contracts (4 core contracts and 10 adapters, 14 names). l3check.py passes 55 of 55 with 0 errors, catches 13 of 13 planted defects from a clean baseline, and passes 0 of 55 on a folder with no specs. Limits: stories and acceptance scenarios are templated, content is only as deep as each matrix row, and contract names stay unresolved until the merger runs l3check.py with --package on the contracts master (module names: aurora_contracts.job, events, settings, permissions, adapters.<component>).
- E0034 [data] One command runs 16 contracts from empty checkout; plain pytest insufficient - In a fresh clone with an empty HOME, `python3 check.py` on the seed aurora_contracts master (job, event, settings, permission, and 12 adapter contracts) prints per-contract counts: 21 of 21 tests passed and 19 of 19 planted breaks caught. Plain `python3 -m pytest -q` exits 0 in 5 planted hazards that check.py fails (test file deleted, new contract with no test, contract deleted with its test, skip, gutted test), and under PYTEST_ADDOPTS it runs 1 of 21 where check.py runs all 21. Limits: adapters are tested with fakes, not the real components; pytest and Python 3.11 or later must be present; run here on 3.13 only; store apps and Private Discuss have no adapter.

This gate ends in one contracts branch. Entries whose title starts with MASTER are attempts at it; the newest accepted one is the swarm's current answer. Score a check 1 only when that single document meets it with numbers carried in, 0.5 when the board meets it but only across separate entries or entries that disagree with each other, 0 otherwise. If there is no master yet, no check scores above 0.5. Score each check on its content even when no master exists yet (0 if the board does not address it, 0.5 if it does). Do not spend an open question on asking for a master document: the script already gives that job to one cell each round. Each open question names one piece of missing or contradictory content, so that four cells can work on four different gaps.

Canon from earlier gates is in gates/*-canon.md and counts as known.

## What to do

1. Score the swarm's current answer (the active entries, plus canon) against every validation check: 1 met with evidence you checked, 0.5 partly, 0 not met. Open the entry files and re-run evidence where a score depends on it.
2. Write up to 4 open questions that tell the cells where the answer is weakest. Make them different from each other, since each goes to different cells. Use your own words and do not reveal the checks. Keep each one under 600 characters and complete in itself: a cell sees only its own question.

Write JSON to `/home/user/MagnaOS/devtank/run1/rounds/r006/referee/score.json` in exactly this shape:

```json
{
 "validation": {
  "V1": 0.5,
  "V2": 0.5,
  "V3": 0.5,
  "V4": 0.5,
  "V5": 0.5,
  "V6": 0.5
 },
 "reran": [
  {
   "entry": "E0000",
   "what": "command or calculation",
   "got": "one number you got"
  }
 ],
 "open_questions": [
  "..."
 ]
}
```

`reran` must list at least three things you ran or recomputed yourself this round, each with a number (fewer only if the board has fewer than three entries with something to run). A score file without them is refused: a score read off entry titles measures how well the cells write titles.

```
```

Do not edit any other file. Re-run scripts on a copy in /tmp, never in place, and one at a time (the machine is shared; a run that would take more than a few minutes may be repeated at a coarser setting, which you then state), so bench outputs are not overwritten. Reply to the orchestrator with one line of 25 words at most.
