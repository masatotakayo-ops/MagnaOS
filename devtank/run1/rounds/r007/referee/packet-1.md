# Referee packet 1 of 1 - round 7 - gate G2 CONTRACTS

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

## Shared trunk

The swarm's shared canon: the 20 most valuable accepted entries, rebuilt every round, plus 4 open slots. Everything else accepted is on the whiteboard.

## Kept
- E0033 [data] Contracts master: aurora_contracts, 95 tests, 53 of 53 breaks caught - bench/r006/w0b7a/master holds the job model, event contract, settings schema (92 settings), permission model, safety gate, and 10 adapter interfaces (49 pinned source or documentation references); `sh test.sh` on an empty copy gives 92 passed, 3 skipped, 95 passed with the clones, and 53 of 53 planted contract breaks fail the suite. The mockup emits 22 events missing from the architecture's event table, and AgentVerse's permission body accepts remember, scope, and permissions, which the adapter must refuse or a standing grant skips the gate. Limits: adapters were run against fake transports only (NOCA's own parser accepted all 6 commands); LiveKit and OpenShell message fields and Keycloak bodies are not checked.
- E0032 [probe] L3 specs for all 55 features, with a check catching 13 plants - gen.py writes spec.md, plan.md, and tasks.md (165 files, Spec Kit headings) for all 55 features from the E0030 matrix, each plan naming its contracts (4 core contracts and 10 adapters, 14 names). l3check.py passes 55 of 55 with 0 errors, catches 13 of 13 planted defects from a clean baseline, and passes 0 of 55 on a folder with no specs. Limits: stories and acceptance scenarios are templated, content is only as deep as each matrix row, and contract names stay unresolved until the merger runs l3check.py with --package on the contracts master (module names: aurora_contracts.job, events, settings, permissions, adapters.<component>).
- E0034 [data] One command runs 16 contracts from empty checkout; plain pytest insufficient - In a fresh clone with an empty HOME, `python3 check.py` on the seed aurora_contracts master (job, event, settings, permission, and 12 adapter contracts) prints per-contract counts: 21 of 21 tests passed and 19 of 19 planted breaks caught. Plain `python3 -m pytest -q` exits 0 in 5 planted hazards that check.py fails (test file deleted, new contract with no test, contract deleted with its test, skip, gutted test), and under PYTEST_ADDOPTS it runs 1 of 21 where check.py runs all 21. Limits: adapters are tested with fakes, not the real components; pytest and Python 3.11 or later must be present; run here on 3.13 only; store apps and Private Discuss have no adapter.

## Open slots
- The event catalog in aurora_contracts (bench/r006/w0b7a/master, data/events.json) lists 49 events, but 42 of them have an empty required list, and the rest name fields without types, so a payload with a wrong type or missing field passes for most events. Give every event, including meeting, message, setting, and setup events, a typed payload (field name and type), and add a test per family that a payload of the wrong type or with a missing field is refused.
- The settings catalog in aurora_contracts (bench/r006/w0b7a/master, data/settings.json) has 92 settings with key, scope, owner, and adminOnly, but none carries a default value, and the lock record lives only in memory rather than in the schema. Add a default for every setting and a lock field to the schema, check each default against the mockup, and add a test that a reset returns the default and that a locked setting refuses a member and accepts an admin change to a new value.
- The L3 plans in bench/r006/w8fc9/specs cite the reuse cache only as a broken path (ev/reuse/<id>.json) and never name a candidate. For the features the gap matrix marks missing (for example calendar, inbox, artifacts, orgchart), read bench/reuse/<id>.json and write into each plan the best candidate project found, its licence, and the plain reason it was adopted or rejected, then make l3check.py fail a missing-row plan that lacks this.
- Every adapter in aurora_contracts is tested against a fake transport only. Stand up a small mock of AgentVerse cloudd (HTTP, standard library) that serves real route paths from the pinned source, drive the AgentVerse adapter against it over a socket, and save output showing a call with no signed-in caller, a call with a forged token, and a Viewer calling a write route are each refused before the mock sees a request, while an Owner read succeeds.

## Canon from earlier gates (settled; full text in gates/)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0021 [data] Settings split: 8 of 92 held by adopted parts today  (G1)
- E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (G1)
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (G1)
- E0020 [data] MASTER: licences by path:line; NOCA service archives block sale  (G1)
- E0024 [law] Device Bridge law: desktop agents need an AURORA service on-device  (G1)
- E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable  (G1)
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour  (G1)
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL  (G1)
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects  (G1)
- E0030 [data] MASTER: 10-30-15 with tool lists, settings split, NOCA archives  (G1)
- E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended  (G1)
- E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents  (G1)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0025 [probe] 4662 packages scanned: crate labels hide GPL espeak-ng in buzz-voice  (G1)
- E0026 [probe] Plain gapfind passes E0022 while 252 of 309 citations dangle  (G1)
- E0027 [data] Published AgentVerse v0.2.0 runs here but lacks 169 source routes  (G1)
- E0028 [data] MASTER now scores 10-30-15 under the plain gapfind command  (G1)
- E0012 [probe] ifcheck: every non-covered row now names a checked outside interface  (G1)

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: The event contract lists every event in the architecture document's interface table plus meeting, message, setting, and setup events, each with a typed payload and a test that rejects a malformed payload  How: run the contract tests and compare with the architecture table
- V2: The job model encodes the seven lifecycle states from the architecture document and rejects an illegal transition (for example Asked to Done) in a test  How: run the job tests
- V3: The permission model encodes Owner, Admin, Member, Viewer, and Guest, delegated admins per desktop, and clearances, and a test shows a Viewer cannot change a workspace setting while an Owner can  How: run the permission tests
- V4: The settings schema carries key, scope (device, me, desktop, workspace), source, default, and lock, and a test shows a locked setting refuses a user change and accepts an admin change  How: run the settings tests
- V5: The adapter interface for AgentVerse sits behind a deny-by-default front gate and a test shows an unauthenticated call to a cloudd route is refused  How: run the adapter tests against a mock cloudd
- V6: For three features chosen from the gap matrix's missing rows, the spec names the reuse-first candidate considered and why it was adopted or not  How: read the specs and the cache in bench/reuse

## Candidates

### E0037  [probe]  Missing-row plans now record reuse decisions; 14 rows have unread candidates
Patch to E0032: all 15 missing-row plans now name the cloned candidate, its licence (cache and licence file), and the matrix decision and reason, and l3check fails the original E0032 plans (15 of 15, 40 of 55 clean); it catches 105 of 105 removed lines and 60 of 60 reversed meanings, with 13 of 13 old plants still caught. 14 of the 15 rows have 75 non-excluded search results nobody read (for example microsoft/teams-sdk for integrations), so a rejection covers one candidate, not the field. Limits: reasons are not verified against the projects, and a contradicting sentence outside the section is not caught.
Evidence (run): bench/r007/wfab7/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r007/wfab7/run.sh ; unread counts are the last line of each missing-row plan.md section under bench/r007/wfab7/specs; apply list in bench/r007/wfab7/CHANGES.txt
Builds on: E0032, E0030   Challenges: -

### E0038  [data]  MASTER: G2 contracts, specs, constitution, 67 of 67 breaks
One master merges E0033, E0034, and E0032: on an empty copy `sh test.sh` gives 166 passed, 5 drift checks skipped, 19 contracts, and 67 of 67 breaks caught (171 passed with the clones), with 55 of 55 specs and a 25-of-25 constitution. It closes trunk slots 1 to 4: typed payloads for 48 of 49 events (reaction.add takes none), defaults and lock field for 92 of 92 settings, candidates in 15 of 15 missing-row plans, and an AgentVerse socket mock that sees 0 requests from refused callers. Comparing with the mockup found setting.changed sends from and to rather than value, and 4 emit shapes that cannot fit; no live component was run.
Evidence (run): bench/r007/w3ebb/model.py
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r007/w3ebb && python3 -B model.py --hazards (under 1 minute); then copy master/ anywhere and run sh test.sh; read report.txt
Builds on: E0033, E0034, E0032, E0030   Challenges: E0033

### E0039  [data]  Settings contract gains defaults, lock records, reset; 61 of 61 caught
All 92 settings now carry a default and a lock field; 90 defaults equal the value the running mockup shows, and me.name and me.email are empty on purpose (the mockup shows a sample person). Reset returns the default, a locked setting refuses a member and takes an admin change, and locks survive a restart through lock_state(). Applied to a copy of the r006 master: 97 passed and 4 skipped on an empty copy, 101 passed with spec, clones and browser, 61 of 61 planted breaks caught (settings 14 of 14). Limits: the mockup's six sample locks do not ship, set() still does not check value type or range, there is no unlock, and defaults come from the mockup opened with ?noboot.
Evidence (run): bench/r007/we3f6/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r007/we3f6/run.sh  (changed files listed in bench/r007/we3f6/CHANGES.txt)
Builds on: E0033   Challenges: -

### E0040  [data]  Typed event payloads: bad payloads accepted fall from 355 to 0
A repair to E0033 (check_payload plus data/payloads.json, shapes for all 49 events) refuses all 374 missing-field, wrong-type, and unknown-field payloads in its test, where the E0033 Ledger.emit accepts 355; the suite gives 150 passed and 3 skipped, and catches 218 of 218 planted payload breaks and E0033's 53 of 53 mutants. The mockup still needs alignment: 49 of 52 literal emit sites match by key names (job.created from inbox and meeting, and setting.changed sending 'to' instead of 'value', do not), and 22 of 24 runtime demo events pass (demo record.start and record.stop send nothing). Limits: the types are this cell's reading of the mockup and contract emitters; call sites were checked for keys only, reaction.add carries no fields, and the three source-drift tests were skipped in the one-command run.
Evidence (run): bench/r007/w5020/run.sh
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r007/w5020/run.sh (about 2 minutes; raw output in run.out)
Builds on: E0033   Challenges: -

### E0041  [law]  Setting law: lock, else set value, else default; locks persist
Repairs E0033's settings contract: all 92 settings now carry a default and a lock field (6 locked in a new company workspace, none for one person); 90 defaults equal the fresh mockup's effective values, and name and email are blank on purpose. The value in force is the lock, else the set value, else the default; only a workspace Owner or Admin passes a lock (never a desktop admin), a personal setting's lock moves only through lock(), and locks survive a restart. Suite: 99 passed and 4 skipped on an empty copy, 103 passed with clones and mockup, 70 of 70 planted breaks caught (settings 23 of 23); limits: get() returns AURORA's last write rather than reading the owning part, undo of a first change is still refused, and writers are fakes.
Evidence (run): bench/r007/wa292/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r007/wa292/run.sh (under 1 minute; needs pytest, node, and Playwright); changed files listed in bench/r007/wa292/CHANGES.txt
Builds on: E0033   Challenges: -

### E0042  [law]  Adapters check what the component sees; E0033 write_file escapes project
In E0033's AgentVerse adapter, an Owner write_file to ' /etc/cron.d/x' or '~/.claude/settings.json' passes, is not held, and agentd's own resolve() (compiled from 9cf7afa) opens a file outside the project; a normal write also stores '{"content": ...}' instead of the content, because cloudd passes the raw body. Law: an adapter validates each argument after the component's rewriting and sends the component's wire bytes; with that fix plus a front that builds the Principal only from a verified RS256 token, a socket mock sees 0 requests for no caller, forged token and Viewer writes, and 115 tests pass (the 8 new ones that hit these defects fail on E0033), 12 of 12 planted breaks caught.
Evidence (run): bench/r007/w5753/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r007/w5753/run.sh (about 3 minutes; needs pytest, rustc, openssl). Mock cloudd with the route table from cloudd/src/api.rs; real cloudd and Keycloak not run, claim names are from documentation, the file write itself is not executed by agentd.
Builds on: E0033, E0005   Challenges: -

## What to do

For each candidate:
1. reproduced - re-run the command, redo the calculation, or open the source. true only if you got the same result yourself. If you could not check it, it is false.
2. redundant_with - the id of an active entry that already says this, or null.
3. gain - 0 none; 1 marginal; 2 it moves a validation check, closes an open slot, or refutes an active entry; 3 major. Judge gain against the validation checks and the gate goal, not against how impressive it sounds.
4. kills - ids of active entries this candidate refutes or replaces (only if reproduced).
5. reason - one sentence that starts with what you ran or opened and one number you got yourself (for example: 'Re-ran hold.py: 0.37 mm rms, as claimed; ...'). A verdict without a number of your own is treated as not reproduced.
Also do one check the author did not: change one input (a seed, a mass, a delay, a tolerance) or recompute one figure a different way. If the claim does not survive it, say so and lower the gain. Expect to find something: in a healthy round some candidates score 0 or 1. A candidate that restates, re-packages or only tidies what the board already holds scores 1 at most.
Exception: a candidate whose title starts with MASTER is the gate's single merged document, and merging is its job. If you accept two MASTER candidates in this batch, say in the note of the better one "LEAD: this master should lead" and why in one line (the orchestrator records it with `lead`). It was built while this round's other candidates were being written, so it cannot contain them; do not count those against it. Judge it against the previous accepted master (or against having none): sample five accepted entries from earlier rounds of this gate and check their numbers are carried in, look for statements that contradict each other or the entries, and run what it says can be run. Gain 2 if it is a step forward: it carries more than the previous master, runs, and adds no new contradiction. Gain 3 if it also settles a disagreement between entries. It then replaces the previous master (put that id under kills). List in your reason what is still missing or in conflict; that is the next merge's work, not a reason to reject. Score it below 2 only if it is worse than the previous master, does not run, or misstates accepted content, and say which.

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r007/referee/verdicts-1.json` in exactly this shape:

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
