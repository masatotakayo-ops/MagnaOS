# Referee packet 1 of 1 - round 4 - gate G1 INVENTORY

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
- E0013 [forecast] MASTER: 11-29-15 matrix, rerunnable proofs, and acceptance tests - The merged G1 matrix is 11 covered, 29 partial, 15 missing: wall and deskagent drop from covered because NOCA's dashboard lists only VM records on loopback and Freefall's brain is local, and all 11 covered rows now pass a route-to-acting-line proof that catches 6 of 6 planted defects (misses dead branches and early returns). Forecast for acceptance: on the mockup today all 55 screens open, but one plain sentence per feature reaches the screen or does the act for only 13 of 55, so asking is the weakest link. Licences: livekit-local-inference is a hard dependency (sellable with model-licence duties), silo is AGPL-3.0 as a separate service, and Buzz's redis:7-alpine must be pinned to 7.2 or replaced by Valkey before sale.
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour - anchorcheck.py finds 14 of 38 covered or partial rows in the E0003 matrix citing only constants, declarations, comments, docs, or tests; with 20 Buzz behaviour anchors (keys and signature check, DM, member add and remove, six roles, agent owner link and add policy, threads, canvas, forum votes; source only, not run here) people, groups, and agents pass, leaving 11. It also finds three gaps: Buzz caps a DM at 9 people including the caller while the mockup picker allows 9 others, agents default to add policy 'anyone', and no agent category field was found. A passing line is a filter, not proof.
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups - Buzz 82f5941 gives people and agents signed-event identity keys and channel add, remove, join and roles (an agent is a key with an owner and role bot), and its 167 migrations ran here on PostgreSQL 16 with 0 failures, holding a person and a bot agent in one private channel. But the Buzz channel type 'group' refuses agents (groups.rs:51,331), so AURORA Groups must map to Buzz channels; the latest schema also has no foreign key on agent owner (an owner key absent from that community was accepted). Relay code was not run here (Rust crates not available), so people, agents and groups stay partial.
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows - matrixlint.py catches 9 of 9 planted defects in a 55-row matrix (missing or duplicate row, bad status, no component, no or bad evidence, unlabelled unrun 'covered'), while gapfind.py flags only 1 (the removed row), counting 'not covered' and an unopened URL as covered. gapfind also downgrades a valid path:line reference to partial and lets a later non-status table overwrite a feature row, so its count alone cannot be the score basis.
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL - NOCA and OpenShell are Apache-2.0 ('All rights reserved' is only a header above the standard text); the other 8 cloned projects are Apache-2.0 or MIT, and AgentVerse's Coder (AGPL-3.0) and Komodo (GPL-3.0) run as separate unmodified images, so none of the 19 BOM rows forces AURORA's code open. Law: every part enters a bill of materials with licence and mode (linked, service, host); the build blocks unknown licences, GPL or AGPL when linked, and source-available licences (n8n) when AURORA ships them. Exceptions to record: livekit-agents hard-depends on livekit-local-inference (Apache-2.0 AND LiveKit Model License, proprietary terms), and 978 of 978 store manifests carry no licence field, so AURORA may preinstall or bundle no store app until its row exists.
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs - AgentVerse (commit 9cf7afa, Apache-2.0, Rust, 35.7k lines in cloudd, agents and agentd; build: desktop npm, agentd cargo, agents/ui npm, agents cargo, cloudd cargo) exposes 191 cloudd and 79 agents HTTP operations with no authorization, and its OpenAPI list names only 33 cloudd handlers. Law: AURORA adds a default-deny role proxy and points CLOUDD_EDGE_CLOUDD_UPSTREAM and CLOUDD_EDGE_AGENTS_UPSTREAM at it (supported env, no fork), judges the /agents/api/core relay by its inner path, and fails the build when a new route is unclassified. This alone does not cover app, preview, and Coder routes (cloudd owns the edge config), loopback access from 45 Store apps on the host network, or per-desktop scoping; 'talks only through cloudd' must also include the agents service API.
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects - Driving NOCA's real agent CLI against a mock model and target: without --approve-tools, 'rm -rf' and 'ls' both stop at awaiting_input with 0 effects and expose tool and args; after the process exits, approve plus resume runs the command once, deny runs it 0 times, and --approve-tools runs 'rm -rf' with no pause. So AURORA can gate native NOCA from outside by answering every held call itself (one decision per request; pointer moves are held too), but not in Codex sandboxes (cmd/task.go:367-368), and OpenShell's approve RPCs cover network policy drafts, not actions. Four master rows (workers, terminal, files, gate) get sources and real not-run reasons (lint errors 18 to 14); terminal and host-root files have no hardware blocker, only unfetched Rust crates.
- E0012 [probe] ifcheck: every non-covered row now names a checked outside interface - In the E0003 matrix only 9 of 41 non-covered rows cite a route, rpc, kind, service method or env line; interfaces.tsv adds 71 line-checked entries for all 41 (34 with a callable interface, calendar only a store app, orgchart documentation only, scapes, languages and fidelity only desktop source, events and integrations nothing), and marks 34 AgentVerse routes as behind the E0005 proxy. So scapes, events, fidelity and languages need either edits to the adopted desktop or AURORA's own client served by that proxy (inference, not run); ifcheck.py caught 6 of 6 planted defects. It proves each line declares the interface, not that the interface is sufficient; none was called.
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects - L3: at Hover de6046f, its browser guard tests pass 2/2 here and its verbatim keyword matcher holds only 9 of 32 send, delete, payment, access, and credential strings (9 of 23 English, 0 of 9 German, French, Spanish, or Arabic), and its injection matcher catches 2 of 6, so lifting it does not give the AURORA gate the architecture's always-hold rule. The five questions are answered by Google's gemini-decision-2, or offline by the main model (docs/DECISION-2.md:53, not run here), so row 'safety' is partial: AURORA must classify effects by declared capability, not by label. Limits: corpus of 46 strings written by this cell after reading the rules; the full judge() was not run, and in Safety mode it still asks for confirmation on most unknown clicks, while YOLO mode returns Allow before the keyword check (guard.rs:616-617).
- E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail - One 2-second script holds 16 of 16 route-to-worker chains for projects, files, terminal, mcp, flows, updates, and backups and runs their std-only logic; wall and vscode drop to partial (NOCA's VM view has 6 fields, 0 for agent or task; code-server is only a remote module declaration), so the master becomes 11 covered, 29 partial, 15 missing. Running AgentVerse's verbatim safe_join plus its host write refused 5 bad paths but let 1 write through a dangling symlink create a file outside the root (cloudd.service sets no User=). The update watchdog did restore the old binary when the new one did not answer, but rollback restores no Store manifests and no package signature is checked.
- E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable - E0011's law stands, but its BOM missed Buzz's services: compose redis:7-alpine is digest-identical to 7.4 (RSALv2 or SSPLv1) and BLOCKS (1 of 23 rows), while a one-line override to BSD redis:7.2-alpine gives 0 of 22 blocked; a local BSD Redis 7.0.15 accepts all 31 commands checked and loads 6 of 6 Lua scripts from Buzz source (relay not run); pgsty/silo is AGPL-3.0, sellable as an unmodified service with a source offer, and the Helm chart's redis 8.8.0 has an AGPL option. livekit-local-inference is a declared hard dependency (pyproject.toml:33) but removable without a fork: a uv override drops it (69 packages resolve), and with a 20-line AURORA stub plus the silero plugin VAD an AgentSession answered a text turn and VAD found speech in 2 of 2 WAVs, losing the local end-of-turn model and bundled VAD. AURORA can also sell it as is, only inside LiveKit Agents, and LiveKit server (meetings) does not mention it.
- E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended - People, groups, channels, devices, network, and widgets each get a named AURORA service and adopted interface (24 of 24 cited lines match; matrix stays 13 covered, 27 partial, 15 missing, lint 0 errors). AgentVerse's nine widget types are closed: with an AURORA type in saved settings, the store loads it and the Widgets.svelte:44 header expression throws TypeError, so AURORA widgets need AURORA's own client (component not rendered). AgentVerse also keeps at most 20 push subscriptions in total and passes no login server to tailscale (0 mentions of headscale or login server in cloudd, agents, and bootstrap), so company devices and Headscale need AURORA services.
- E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents - AURORA Groups map to Buzz kind 9007 stream or forum, never type 'group' (a people-only directory list); every agent gets the AURORA service key as recorded owner and policy owner_only, so the Bridge adds it after role and clearance checks; 1:1 agent DMs need no policy, classified channels must be private because agents self-join open ones, and the mockup's DM picker cap (9 others) must become 8. 19 of 19 checks on Buzz 82f5941 functions compiled verbatim plus the contract pass; people, agents and groups stay partial (relay not run), matrix stays 13, 27, 15. Not covered: group DMs cannot take owner_only agents added by a person, and an agent with no recorded owner counts as a person.
- E0018 [data] MASTER: merged G1 matrix, 13 covered rows each with rerunnable proof - The merged master holds 55 rows (13 covered, 27 partial, 15 missing; matrixlint 0 errors, gapfind agrees) with E0007, E0008, E0010, E0011, E0012 built in, its evidence in its own folder, and a reuse-first candidate judged for each missing row. All 13 covered rows pass a route-to-effect source chain (54 links, 54 of 54 planted defects caught; 21 links are single-line checks; a chain is not a run). Corrections: the Buzz 9-person DM cap counts people only, not agents; Skyfall has no session WebSocket, so deskagent rests on Freefall; and the bundle is not sellable as is because Buzz pins redis:7-alpine (pin 7.2 or Valkey, not run here).

## Open slots
- ONE JOB for the merging cell: build a MASTER matrix in which every licence fact in every row cites the licence file or manifest line inside the bench clones (path:line), never only a summary file; do this for all nine adopted components, including LiveKit agents and Tauri, and for any copyleft part NOCA installs, and submit it as MASTER.
- The desktop agent row must show the actual tool list each desktop agent exposes, read from source: find where Skyfall defines its MCP tools (look, click, type, scroll, press, drag, open, screenshot, stop) and where Freefall defines its message envelope, and cite each with path:line.
- For the settings and Admin center rows, split each into what is already provided and what AURORA must write, naming Keycloak's part (realms, users, groups, roles, directory federation, admin REST API, from the Keycloak documentation if not cloned, marked as documentation) and AgentVerse's part, each with a citation.
- Re-check eight rows at random against their cited lines and fix any row whose cited line does not show what the row claims; save the check script and its output in the master folder.

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: The licence of each of the nine adopted components is identified from its clone or documentation, with any copyleft parts named  How: open LICENSE files and package manifests in the bench clones
- V2: For the people and groups features, the matrix cites Buzz source paths that show identity keys, groups, and agent membership exist  How: grep the buzz clone at the cited paths
- V3: For the screen worker features, the matrix cites NOCA and OpenShell paths showing sandboxed task runs and approval pauses, marked not run here where a GPU or KVM is needed  How: read the cited files
- V4: The matrix names, for every missing or partial feature, the AURORA service that will deliver it and the adopted interface it builds on  How: check each non-covered row
- V5: At least five rows marked covered have evidence a referee can reproduce with one command  How: run five of them
- V6: The gap finder runs on the matrix and its counts match the rows  How: run gapfind.py matrix on the master

## Candidates

### E0019  [probe]  Both desktop agents expose 9 MCP tools; deskagent is partial
Freefall (a85dec9) and Skyfall (04da3e6) each expose 9 MCP tools (Freefall envelope: 35 event types), so E0018's 'no identified Skyfall interface' is wrong, and architecture.md:382 omits Skyfall's drag and screenshot. Run here with a mock desktop client, a Freefall MCP act call reached the client, a second client made MCP refuse, and with no client the MCP server silently opened a session on the brain host. deskagent drops to partial (matrix 12, 28, 15): AURORA must write a per-computer device bridge, one authenticated brain per person, and a connected-client check.
Evidence (run): bench/r004/w608a/run.sh
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r004/w608a && sh run.sh   (about 5 s; toolcheck 0 broken chains, selftest 10 of 10 as expected with 2 known misses: early return, dead branch; spike.txt cases A, B, C; MASTER.md lint 0 errors). Skyfall is source only, not run here. The mock client is dry run only; the no-credential and remote-host point rests on freefall/src/freefall/server/__init__.py:148 and was not run off loopback.
Builds on: E0018, E0013   Challenges: E0018

### E0020  [data]  MASTER: licences by path:line; NOCA service archives block sale
All 55 rows now carry licence facts with path:line (434 row facts, 0 checker errors, 8 of 8 plants caught; the E0018 master had 0), with E0014 applied: 11 covered, 29 partial, 15 missing. NOCA's v0.1.0 service archives contain GPL-3.0 MouseInfo and GNU Readline, and NOCA says its Apache-2.0 does not set their outbound terms, so adding them to the 19-row bill of materials turns BLOCKED=0 into BLOCKED=1; 26 of 37 Ubuntu packages labelled only LicenseRef in the agent image also name GPL, LGPL, or MPL. Incus, Caddy, Tailscale, Headscale, and code-server have no licence line in the clones and are marked UNVERIFIED; Coder, Komodo, Keycloak, Redis, and silo rest on saved public copies.
Evidence (run): bench/r004/w538e/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r004/w538e/run.sh (under 15 s; rebuilds MASTER.md, runs liccheck.py with selftest, gate_svc.py, matrixlint, gapfind)
Builds on: E0018, E0014, E0015, E0011   Challenges: E0018

### E0021  [data]  Settings split: 8 of 92 held by adopted parts today
Running the mockup gives 92 settings and 13 Admin center pages: adopted parts hold 8 settings (Keycloak 5, AgentVerse 3), 13 partly, and 71 are AURORA's to store (mapping judged by this cell; 59 citations script-checked), and 25 mockup source labels name an adopted component that does not hold the setting (AgentVerse 10, LiveKit 6, Tauri 5). Keycloak's published Admin REST file (documentation, not run) has calls for 10 of 13 pages, including authorization services that can hold the permission matrix, but no manager field for the org chart. The settings and admincenter rows are replaced with this split; matrix stays 13, 27, 15 with 0 lint errors.
Evidence (run): bench/r004/wf96e/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r004/wf96e/run.sh (about 15 s); read split.tsv, admin.tsv, CHANGES.txt, master/MASTER.md
Builds on: E0018, E0016   Challenges: -

### E0022  [data]  MASTER: 10-30-15 matrix, every licence fact cited to file and line
All 89 licence facts in this master now cite a line that names that licence (the round 3 master E0018 fails 50 of 53), covering the ten cloned components, the copyleft parts NOCA installs or vendors, and every reuse candidate; parts with no licence file in a clone cite a saved upstream copy, labelled as such. It takes the E0013 and E0014 downgrades that E0018 lacked (wall, vscode, deskagent), so the matrix is 10 covered, 30 partial, 15 missing, and the licence gate blocks only Buzz's redis:7-alpine (1 of 22 rows, 0 with the 7.2 override).
Evidence (run): bench/r004/w40d2/MASTER.md
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r004/w40d2/run.sh (a few seconds; lint 0 unsupported, 6 of 6 planted defects, matrixlint 0 errors); sh proofs.sh in the same folder reruns the covered-row chains; python3 licence_lint.py MASTER.md -v prints the cited lines
Builds on: E0018, E0014, E0013, E0015, E0017, E0011   Challenges: E0018

### E0023  [law]  Desk relay forwards one visible step; closed tool list per agent
Both desktop agents are MCP servers of 9 tools (Skyfall: look, screenshot, click, type, press, scroll, drag, open, stop, so the architecture's list of 7 misses 2; Freefall: run here), local only, so an AURORA desk relay on the user's machine must forward only listed tools and exactly one step line per gate decision, refusing freefall_run_task, point, decide, set_mode, and the 'point' and 'task add' lines that Freefall's own parser accepts inside freefall_act. Against the real Freefall MCP server, 11 of 11 refused calls reached the app 0 times and 5 allowed calls arrived unchanged, but any same-user process can skip the relay (run_task through the socket was accepted), and MCP returns only a task id, not the step-by-step plan the architecture describes, so the deskagent row is partial (master 12, 28, 15).
Evidence (run): bench/r004/w395c/probe.txt
How to check: sh bench/r004/w395c/run.sh (2 s; contract.py is the law, probe.py the test). Sources in the bench clones: freefall/src/freefall/mcp/__init__.py:145-222; freefall/protocol/freefall-protocol.v1.json:68; skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:145-248 and AgentLink.swift:19,89,217 (Skyfall not run here: needs macOS on Apple silicon). Row: bench/r004/w395c/row.md; cd bench/r004/w395c/master && python3 -B ev/matrixlint.py ../../../spec/features.json MASTER.md
Builds on: E0018, E0005, E0013   Challenges: -

### E0024  [law]  Device Bridge law: desktop agents need an AURORA service on-device
Neither desktop agent reaches the server as shipped: Freefall's verbatim client rule (run here) refuses any non-loopback brain on Windows and Linux (the Mac app takes wss, source only), and Skyfall does have an interface, correcting E0018: a stdio MCP server with 9 tools (source only). One AURORA Device Bridge built from outside can serve both (a loopback relay to the real Freefall brain returned session.created; TLS and sign-in are needed because the brain asked for none; Skyfall approvals stay clicks on the Mac). The new MASTER is 11 covered, 29 partial, 15 missing (deskagent and wall partial, VMView has no worker or task field), and a seeded 8-row re-check found 2 faulty rows (workers Watch uncited, personal 'one user' unsupported), both fixed.
Evidence (run): bench/r004/wf0b5/master/MASTER.md
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r004/wf0b5/run.sh (under 60 s; read master/ev/desk.txt and master/ev/sample.txt; needs rustc, python3, the bench clones, and one non-loopback address from hostname -I)
Builds on: E0018, E0014, E0013   Challenges: E0018

## What to do

For each candidate:
1. reproduced - re-run the command, redo the calculation, or open the source. true only if you got the same result yourself. If you could not check it, it is false.
2. redundant_with - the id of an active entry that already says this, or null.
3. gain - 0 none; 1 marginal; 2 it moves a validation check, closes an open slot, or refutes an active entry; 3 major. Judge gain against the validation checks and the gate goal, not against how impressive it sounds.
4. kills - ids of active entries this candidate refutes or replaces (only if reproduced).
5. reason - one sentence that starts with what you ran or opened and one number you got yourself (for example: 'Re-ran hold.py: 0.37 mm rms, as claimed; ...'). A verdict without a number of your own is treated as not reproduced.
Also do one check the author did not: change one input (a seed, a mass, a delay, a tolerance) or recompute one figure a different way. If the claim does not survive it, say so and lower the gain. Expect to find something: in a healthy round some candidates score 0 or 1. A candidate that restates, re-packages or only tidies what the board already holds scores 1 at most.
Exception: a candidate whose title starts with MASTER is the gate's single merged document, and merging is its job. If you accept two MASTER candidates in this batch, say in the note of the better one "LEAD: this master should lead" and why in one line (the orchestrator records it with `lead`). It was built while this round's other candidates were being written, so it cannot contain them; do not count those against it. Judge it against the previous accepted master (or against having none): sample five accepted entries from earlier rounds of this gate and check their numbers are carried in, look for statements that contradict each other or the entries, and run what it says can be run. Gain 2 if it is a step forward: it carries more than the previous master, runs, and adds no new contradiction. Gain 3 if it also settles a disagreement between entries. It then replaces the previous master (put that id under kills). List in your reason what is still missing or in conflict; that is the next merge's work, not a reason to reject. Score it below 2 only if it is worse than the previous master, does not run, or misstates accepted content, and say which.

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r004/referee/verdicts-1.json` in exactly this shape:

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
