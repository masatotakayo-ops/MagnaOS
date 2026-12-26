# Scorer packet - round 2 - gate G1 INVENTORY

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

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: The licence of each of the nine adopted components is identified from its clone or documentation, with any copyleft parts named  How: open LICENSE files and package manifests in the bench clones
- V2: For the people and groups features, the matrix cites Buzz source paths that show identity keys, groups, and agent membership exist  How: grep the buzz clone at the cited paths
- V3: For the screen worker features, the matrix cites NOCA and OpenShell paths showing sandboxed task runs and approval pauses, marked not run here where a GPU or KVM is needed  How: read the cited files
- V4: The matrix names, for every missing or partial feature, the AURORA service that will deliver it and the adopted interface it builds on  How: check each non-covered row
- V5: At least five rows marked covered have evidence a referee can reproduce with one command  How: run five of them
- V6: The gap finder runs on the matrix and its counts match the rows  How: run gapfind.py matrix on the master

## Active entries (9). Full text and evidence: board/entries/<id>.md

- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows - matrixlint.py catches 9 of 9 planted defects in a 55-row matrix (missing or duplicate row, bad status, no component, no or bad evidence, unlabelled unrun 'covered'), while gapfind.py flags only 1 (the removed row), counting 'not covered' and an unopened URL as covered. gapfind also downgrades a valid path:line reference to partial and lets a later non-status table overwrite a feature row, so its count alone cannot be the score basis.
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs - AgentVerse (commit 9cf7afa, Apache-2.0, Rust, 35.7k lines in cloudd, agents and agentd; build: desktop npm, agentd cargo, agents/ui npm, agents cargo, cloudd cargo) exposes 191 cloudd and 79 agents HTTP operations with no authorization, and its OpenAPI list names only 33 cloudd handlers. Law: AURORA adds a default-deny role proxy and points CLOUDD_EDGE_CLOUDD_UPSTREAM and CLOUDD_EDGE_AGENTS_UPSTREAM at it (supported env, no fork), judges the /agents/api/core relay by its inner path, and fails the build when a new route is unclassified. This alone does not cover app, preview, and Coder routes (cloudd owns the edge config), loopback access from 45 Store apps on the host network, or per-desktop scoping; 'talks only through cloudd' must also include the agents service API.
- E0009 [data] MASTER: G1 gap matrix, 13 covered, 27 partial, 15 missing - bench/r002/wf2fd/MASTER.md merges E0001, E0003, E0005, and E0006 into one 55-row matrix (13 covered, 27 partial, 15 missing; matrixlint 0 errors, gapfind agrees) with AgentVerse facts, licences, adopted interfaces by path:line, and Buzz identity, membership, and agent-role lines. New runs: NOCA's approval pause passes 42 of 42 control tests with a scripted model, and AgentVerse's gate.rs renderer compiled verbatim gives the granted routes and a default 403. Decide and evolve move from missing to partial because AgentVerse already queues pending decisions and lets the owner accept agent-proposed skills; channels moves from covered to partial.
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects - L3: at Hover de6046f, its browser guard tests pass 2/2 here and its verbatim keyword matcher holds only 9 of 32 send, delete, payment, access, and credential strings (9 of 23 English, 0 of 9 German, French, Spanish, or Arabic), and its injection matcher catches 2 of 6, so lifting it does not give the AURORA gate the architecture's always-hold rule. The five questions are answered by Google's gemini-decision-2, or offline by the main model (docs/DECISION-2.md:53, not run here), so row 'safety' is partial: AURORA must classify effects by declared capability, not by label. Limits: corpus of 46 strings written by this cell after reading the rules; the full judge() was not run, and in Safety mode it still asks for confirmation on most unknown clicks, while YOLO mode returns Allow before the keyword check (guard.rs:616-617).
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour - anchorcheck.py finds 14 of 38 covered or partial rows in the E0003 matrix citing only constants, declarations, comments, docs, or tests; with 20 Buzz behaviour anchors (keys and signature check, DM, member add and remove, six roles, agent owner link and add policy, threads, canvas, forum votes; source only, not run here) people, groups, and agents pass, leaving 11. It also finds three gaps: Buzz caps a DM at 9 people including the caller while the mockup picker allows 9 others, agents default to add policy 'anyone', and no agent category field was found. A passing line is a filter, not proof.
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects - Driving NOCA's real agent CLI against a mock model and target: without --approve-tools, 'rm -rf' and 'ls' both stop at awaiting_input with 0 effects and expose tool and args; after the process exits, approve plus resume runs the command once, deny runs it 0 times, and --approve-tools runs 'rm -rf' with no pause. So AURORA can gate native NOCA from outside by answering every held call itself (one decision per request; pointer moves are held too), but not in Codex sandboxes (cmd/task.go:367-368), and OpenShell's approve RPCs cover network policy drafts, not actions. Four master rows (workers, terminal, files, gate) get sources and real not-run reasons (lint errors 18 to 14); terminal and host-root files have no hardware blocker, only unfetched Rust crates.
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups - Buzz 82f5941 gives people and agents signed-event identity keys and channel add, remove, join and roles (an agent is a key with an owner and role bot), and its 167 migrations ran here on PostgreSQL 16 with 0 failures, holding a person and a bot agent in one private channel. But the Buzz channel type 'group' refuses agents (groups.rs:51,331), so AURORA Groups must map to Buzz channels; the latest schema also has no foreign key on agent owner (an owner key absent from that community was accepted). Relay code was not run here (Rust crates not available), so people, agents and groups stay partial.
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL - NOCA and OpenShell are Apache-2.0 ('All rights reserved' is only a header above the standard text); the other 8 cloned projects are Apache-2.0 or MIT, and AgentVerse's Coder (AGPL-3.0) and Komodo (GPL-3.0) run as separate unmodified images, so none of the 19 BOM rows forces AURORA's code open. Law: every part enters a bill of materials with licence and mode (linked, service, host); the build blocks unknown licences, GPL or AGPL when linked, and source-available licences (n8n) when AURORA ships them. Exceptions to record: livekit-agents hard-depends on livekit-local-inference (Apache-2.0 AND LiveKit Model License, proprietary terms), and 978 of 978 store manifests carry no licence field, so AURORA may preinstall or bundle no store app until its row exists.
- E0012 [probe] ifcheck: every non-covered row now names a checked outside interface - In the E0003 matrix only 9 of 41 non-covered rows cite a route, rpc, kind, service method or env line; interfaces.tsv adds 71 line-checked entries for all 41 (34 with a callable interface, calendar only a store app, orgchart documentation only, scapes, languages and fidelity only desktop source, events and integrations nothing), and marks 34 AgentVerse routes as behind the E0005 proxy. So scapes, events, fidelity and languages need either edits to the adopted desktop or AURORA's own client served by that proxy (inference, not run); ifcheck.py caught 6 of 6 planted defects. It proves each line declares the interface, not that the interface is sufficient; none was called.

This gate ends in one gap matrix. Entries whose title starts with MASTER are attempts at it; the newest accepted one is the swarm's current answer. Score a check 1 only when that single document meets it with numbers carried in, 0.5 when the board meets it but only across separate entries or entries that disagree with each other, 0 otherwise. If there is no master yet, no check scores above 0.5. Score each check on its content even when no master exists yet (0 if the board does not address it, 0.5 if it does). Do not spend an open question on asking for a master document: the script already gives that job to one cell each round. Each open question names one piece of missing or contradictory content, so that four cells can work on four different gaps.

## What to do

1. Score the swarm's current answer (the active entries, plus canon) against every validation check: 1 met with evidence you checked, 0.5 partly, 0 not met. Open the entry files and re-run evidence where a score depends on it.
2. Write up to 4 open questions that tell the cells where the answer is weakest. Make them different from each other, since each goes to different cells. Use your own words and do not reveal the checks. Keep each one under 600 characters and complete in itself: a cell sees only its own question.

Write JSON to `/home/user/MagnaOS/devtank/run1/rounds/r002/referee/score.json` in exactly this shape:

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
