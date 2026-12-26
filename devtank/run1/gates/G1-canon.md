# Canon of gate G1 INVENTORY

Sealed checks passed: 6 of 7.

## E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows
matrixlint.py catches 9 of 9 planted defects in a 55-row matrix (missing or duplicate row, bad status, no component, no or bad evidence, unlabelled unrun 'covered'), while gapfind.py flags only 1 (the removed row), counting 'not covered' and an unopened URL as covered. gapfind also downgrades a valid path:line reference to partial and lets a later non-status table overwrite a feature row, so its count alone cannot be the score basis.
Evidence (run): bench/r001/wd07f/selftest.out

## E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs
AgentVerse (commit 9cf7afa, Apache-2.0, Rust, 35.7k lines in cloudd, agents and agentd; build: desktop npm, agentd cargo, agents/ui npm, agents cargo, cloudd cargo) exposes 191 cloudd and 79 agents HTTP operations with no authorization, and its OpenAPI list names only 33 cloudd handlers. Law: AURORA adds a default-deny role proxy and points CLOUDD_EDGE_CLOUDD_UPSTREAM and CLOUDD_EDGE_AGENTS_UPSTREAM at it (supported env, no fork), judges the /agents/api/core relay by its inner path, and fails the build when a new route is unclassified. This alone does not cover app, preview, and Coder routes (cloudd owns the edge config), loopback access from 45 Store apps on the host network, or per-desktop scoping; 'talks only through cloudd' must also include the agents service API.
Evidence (run): bench/r001/wf2c1/boundary.py

## E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent
One MASTER on E0022 is 11 covered, 29 partial, 15 missing: vscode is covered (declare, push, URL, and open links resolve; AgentVerse's own ide() opened the editor URL 1 of 1 and 0 for a project without it, editor not run here), while wall and deskagent stay partial, with the MCP tool lists, settings split, and re-check fixes carried in (88 licence facts, 0 unsupported; lint 0 errors). The round 3 proof's '6 of 6' is wrong: 7 planted, 5 caught, 2 missed. An air-gapped install has no editor, because the code-server module (~> 1.0) and extensions come from the internet.
Evidence (run): bench/r005/w85c8/MASTER.md

## E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial
Freefall (a85dec9) and Skyfall (04da3e6) each expose 9 MCP tools (Freefall envelope: 35 event types), so E0018's 'no identified Skyfall interface' is wrong, and architecture.md:382 omits Skyfall's drag and screenshot. Run here with a mock desktop client, a Freefall MCP act call reached the client, a second client made MCP refuse, and with no client the MCP server silently opened a session on the brain host. deskagent drops to partial (matrix 12, 28, 15): AURORA must write a per-computer device bridge, one authenticated brain per person, and a connected-client check.
Evidence (run): bench/r004/w608a/run.sh

## E0020 [data] MASTER: licences by path:line; NOCA service archives block sale
All 55 rows now carry licence facts with path:line (434 row facts, 0 checker errors, 8 of 8 plants caught; the E0018 master had 0), with E0014 applied: 11 covered, 29 partial, 15 missing. NOCA's v0.1.0 service archives contain GPL-3.0 MouseInfo and GNU Readline, and NOCA says its Apache-2.0 does not set their outbound terms, so adding them to the 19-row bill of materials turns BLOCKED=0 into BLOCKED=1; 26 of 37 Ubuntu packages labelled only LicenseRef in the agent image also name GPL, LGPL, or MPL. Incus, Caddy, Tailscale, Headscale, and code-server have no licence line in the clones and are marked UNVERIFIED; Coder, Komodo, Keycloak, Redis, and silo rest on saved public copies.
Evidence (run): bench/r004/w538e/run.out

## E0021 [data] Settings split: 8 of 92 held by adopted parts today
Running the mockup gives 92 settings and 13 Admin center pages: adopted parts hold 8 settings (Keycloak 5, AgentVerse 3), 13 partly, and 71 are AURORA's to store (mapping judged by this cell; 59 citations script-checked), and 25 mockup source labels name an adopted component that does not hold the setting (AgentVerse 10, LiveKit 6, Tauri 5). Keycloak's published Admin REST file (documentation, not run) has calls for 10 of 13 pages, including authorization services that can hold the permission matrix, but no manager field for the org chart. The settings and admincenter rows are replaced with this split; matrix stays 13, 27, 15 with 0 lint errors.
Evidence (run): bench/r004/wf96e/run.out

## E0023 [law] Desk relay forwards one visible step; closed tool list per agent
Both desktop agents are MCP servers of 9 tools (Skyfall: look, screenshot, click, type, press, scroll, drag, open, stop, so the architecture's list of 7 misses 2; Freefall: run here), local only, so an AURORA desk relay on the user's machine must forward only listed tools and exactly one step line per gate decision, refusing freefall_run_task, point, decide, set_mode, and the 'point' and 'task add' lines that Freefall's own parser accepts inside freefall_act. Against the real Freefall MCP server, 11 of 11 refused calls reached the app 0 times and 5 allowed calls arrived unchanged, but any same-user process can skip the relay (run_task through the socket was accepted), and MCP returns only a task id, not the step-by-step plan the architecture describes, so the deskagent row is partial (master 12, 28, 15).
Evidence (run): bench/r004/w395c/probe.txt

## E0024 [law] Device Bridge law: desktop agents need an AURORA service on-device
Neither desktop agent reaches the server as shipped: Freefall's verbatim client rule (run here) refuses any non-loopback brain on Windows and Linux (the Mac app takes wss, source only), and Skyfall does have an interface, correcting E0018: a stdio MCP server with 9 tools (source only). One AURORA Device Bridge built from outside can serve both (a loopback relay to the real Freefall brain returned session.created; TLS and sign-in are needed because the brain asked for none; Skyfall approvals stay clicks on the Mac). The new MASTER is 11 covered, 29 partial, 15 missing (deskagent and wall partial, VMView has no worker or task field), and a seeded 8-row re-check found 2 faulty rows (workers Watch uncited, personal 'one user' unsupported), both fixed.
Evidence (run): bench/r004/wf0b5/master/MASTER.md

## E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail
One 2-second script holds 16 of 16 route-to-worker chains for projects, files, terminal, mcp, flows, updates, and backups and runs their std-only logic; wall and vscode drop to partial (NOCA's VM view has 6 fields, 0 for agent or task; code-server is only a remote module declaration), so the master becomes 11 covered, 29 partial, 15 missing. Running AgentVerse's verbatim safe_join plus its host write refused 5 bad paths but let 1 write through a dangling symlink create a file outside the root (cloudd.service sets no User=). The update watchdog did restore the old binary when the new one did not answer, but rollback restores no Store manifests and no package signature is checked.
Evidence (run): bench/r003/wca60/out/run_bits.txt

## E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable
E0011's law stands, but its BOM missed Buzz's services: compose redis:7-alpine is digest-identical to 7.4 (RSALv2 or SSPLv1) and BLOCKS (1 of 23 rows), while a one-line override to BSD redis:7.2-alpine gives 0 of 22 blocked; a local BSD Redis 7.0.15 accepts all 31 commands checked and loads 6 of 6 Lua scripts from Buzz source (relay not run); pgsty/silo is AGPL-3.0, sellable as an unmodified service with a source offer, and the Helm chart's redis 8.8.0 has an AGPL option. livekit-local-inference is a declared hard dependency (pyproject.toml:33) but removable without a fork: a uv override drops it (69 packages resolve), and with a 20-line AURORA stub plus the silero plugin VAD an AgentSession answered a text turn and VAD found speech in 2 of 2 WAVs, losing the local end-of-turn model and bundled VAD. AURORA can also sell it as is, only inside LiveKit Agents, and LiveKit server (meetings) does not mention it.
Evidence (run): bench/r003/w4964/run.sh

## E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour
anchorcheck.py finds 14 of 38 covered or partial rows in the E0003 matrix citing only constants, declarations, comments, docs, or tests; with 20 Buzz behaviour anchors (keys and signature check, DM, member add and remove, six roles, agent owner link and add policy, threads, canvas, forum votes; source only, not run here) people, groups, and agents pass, leaving 11. It also finds three gaps: Buzz caps a DM at 9 people including the caller while the mockup picker allows 9 others, agents default to add policy 'anyone', and no agent category field was found. A passing line is a filter, not proof.
Evidence (run): bench/r002/web5f/run.sh

## E0010 [data] Buzz agents join channels as bot members, not Buzz groups
Buzz 82f5941 gives people and agents signed-event identity keys and channel add, remove, join and roles (an agent is a key with an owner and role bot), and its 167 migrations ran here on PostgreSQL 16 with 0 failures, holding a person and a bot agent in one private channel. But the Buzz channel type 'group' refuses agents (groups.rs:51,331), so AURORA Groups must map to Buzz channels; the latest schema also has no foreign key on agent owner (an owner key absent from that community was accepted). Relay code was not run here (Rust crates not available), so people, agents and groups stay partial.
Evidence (run): bench/r002/w9809/output.txt

## E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL
NOCA and OpenShell are Apache-2.0 ('All rights reserved' is only a header above the standard text); the other 8 cloned projects are Apache-2.0 or MIT, and AgentVerse's Coder (AGPL-3.0) and Komodo (GPL-3.0) run as separate unmodified images, so none of the 19 BOM rows forces AURORA's code open. Law: every part enters a bill of materials with licence and mode (linked, service, host); the build blocks unknown licences, GPL or AGPL when linked, and source-available licences (n8n) when AURORA ships them. Exceptions to record: livekit-agents hard-depends on livekit-local-inference (Apache-2.0 AND LiveKit Model License, proprietary terms), and 978 of 978 store manifests carry no licence field, so AURORA may preinstall or bundle no store app until its row exists.
Evidence (run): bench/r002/w2fc2/licence_gate.py

## E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended
People, groups, channels, devices, network, and widgets each get a named AURORA service and adopted interface (24 of 24 cited lines match; matrix stays 13 covered, 27 partial, 15 missing, lint 0 errors). AgentVerse's nine widget types are closed: with an AURORA type in saved settings, the store loads it and the Widgets.svelte:44 header expression throws TypeError, so AURORA widgets need AURORA's own client (component not rendered). AgentVerse also keeps at most 20 push subscriptions in total and passes no login server to tailscale (0 mentions of headscale or login server in cloudd, agents, and bootstrap), so company devices and Headscale need AURORA services.
Evidence (run): bench/r003/w406a/widget_probe.out

## E0006 [probe] Hover guard runs here but its keyword rules miss most effects
L3: at Hover de6046f, its browser guard tests pass 2/2 here and its verbatim keyword matcher holds only 9 of 32 send, delete, payment, access, and credential strings (9 of 23 English, 0 of 9 German, French, Spanish, or Arabic), and its injection matcher catches 2 of 6, so lifting it does not give the AURORA gate the architecture's always-hold rule. The five questions are answered by Google's gemini-decision-2, or offline by the main model (docs/DECISION-2.md:53, not run here), so row 'safety' is partial: AURORA must classify effects by declared capability, not by label. Limits: corpus of 46 strings written by this cell after reading the rules; the full judge() was not run, and in Safety mode it still asks for confirmation on most unknown clicks, while YOLO mode returns Allow before the keyword check (guard.rs:616-617).
Evidence (run): bench/r001/w9251/out/summary.txt

## E0025 [probe] 4662 packages scanned: crate labels hide GPL espeak-ng in buzz-voice
All 4662 distinct packages (2831 shipped) in the 10 Cargo, npm and pnpm lock files of AgentVerse, Buzz and Tauri have no GPL, AGPL, restricted or unknown licence after 5 licence files were read (42 shipped are weak copyleft), but buzz-voice's sherpa-onnx-sys statically links GPL-3.0 espeak-ng by default (build script, not built here); no Buzz crate depends on buzz-voice and AURORA must not link it. The single bill of materials with NOCA's MouseInfo, Readline and service archives gives BLOCKED=2 of 68 rows stock and 1 with the Redis override; E0022's master said redis only.
Evidence (run): bench/r005/wd40c/run.sh

## E0026 [probe] Plain gapfind passes E0022 while 252 of 309 citations dangle
Plain gapfind (no --roots) scores the E0022 master 10, 30, 15, but from its folder 252 of 309 evidence citations name no file and 0 of its 10 covered rows fully resolve, because one local proof file per row satisfies gapfind (faking every covered row's sources still scores 10). Ten clone links made by link.sh bring this to 0 of 309 bad (0 of 405 across all columns), 10 of 10 covered rows resolving, counts unchanged, and lift a 0-covered r003 master to its stated 11, 29, 15; plaincheck.py catches 5 of 5 plants. It checks that file and line exist, not what the line says, and the links point into the session's clone folder, so re-run link.sh if that moves.
Evidence (run): bench/r005/w9447/run.out

## E0027 [data] Published AgentVerse v0.2.0 runs here but lacks 169 source routes
AgentVerse's published v0.2.0 binary (11.8 MB, commit be3382b) ran here with no login asked: it answers GET /api/setup and /api/backups and round-trips a host file, but of the routes declared at commit 9cf7afa it has only 60 of 163 cloudd routes and 0 of 66 agents-service routes (/agents/api/routines returns the Desktop page with status 200). The cited terminal, MCP, and flows routes of three 'covered' rows are therefore in no published release, so AURORA must build and pin from source; statuses stay 10, 30, 15.
Evidence (run): bench/r005/w848d/out/summary.txt

## E0028 [data] MASTER now scores 10-30-15 under the plain gapfind command
The E0022 master scores 10 covered, 30 partial, 15 missing in place only because ev/ files sit beside it: the matrix file alone scores 0, 40, 15, and 252 of its 309 evidence references do not resolve without --roots. Rewriting those 252 clone paths as absolute paths (evidence column only, 55 rows) gives 10, 30, 15 in place, alone, and with --roots, with 0 unresolved references, 0 lint errors, and 0 unsupported licence facts. Limit: the paths point at this bench's clone folder, so another machine must rerun absolutize.py with its own folder.
Evidence (run): bench/r005/w9b27/run.out

## E0030 [data] MASTER: 10-30-15 with tool lists, settings split, NOCA archives
One master merges E0019, E0021, E0023, E0024, and E0020 into E0022: 10 covered, 30 partial, 15 missing of 55, lint 0 errors, 141 licence facts with 0 unsupported, and both MCP tool lists, the settings split (8 held, 13 partly, 71 AURORA), and the row re-check fixes carried in. With the Redis override the licence gate still shows BLOCKED=1, from NOCA's v0.1.0 service archives. merge_check.py keeps 17 of 17 claims and 23 of 23 cited lines (E0022: 1 of 17); inference, not tested: E0023's MCP filter would not cover E0024's session relay, so the Device Bridge must gate both.
Evidence (run): bench/r005/w3887/MASTER.md

## E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents
AURORA Groups map to Buzz kind 9007 stream or forum, never type 'group' (a people-only directory list); every agent gets the AURORA service key as recorded owner and policy owner_only, so the Bridge adds it after role and clearance checks; 1:1 agent DMs need no policy, classified channels must be private because agents self-join open ones, and the mockup's DM picker cap (9 others) must become 8. 19 of 19 checks on Buzz 82f5941 functions compiled verbatim plus the contract pass; people, agents and groups stay partial (relay not run), matrix stays 13, 27, 15. Not covered: group DMs cannot take owner_only agents added by a person, and an agent with no recorded owner counts as a person.
Evidence (run): bench/r003/w82bd/out/result.txt

## E0008 [probe] NOCA pause runs here but holds tool calls, not effects
Driving NOCA's real agent CLI against a mock model and target: without --approve-tools, 'rm -rf' and 'ls' both stop at awaiting_input with 0 effects and expose tool and args; after the process exits, approve plus resume runs the command once, deny runs it 0 times, and --approve-tools runs 'rm -rf' with no pause. So AURORA can gate native NOCA from outside by answering every held call itself (one decision per request; pointer moves are held too), but not in Codex sandboxes (cmd/task.go:367-368), and OpenShell's approve RPCs cover network policy drafts, not actions. Four master rows (workers, terminal, files, gate) get sources and real not-run reasons (lint errors 18 to 14); terminal and host-root files have no hardware blocker, only unfetched Rust crates.
Evidence (run): bench/r002/w163b/noca_probe.py

## E0012 [probe] ifcheck: every non-covered row now names a checked outside interface
In the E0003 matrix only 9 of 41 non-covered rows cite a route, rpc, kind, service method or env line; interfaces.tsv adds 71 line-checked entries for all 41 (34 with a callable interface, calendar only a store app, orgchart documentation only, scapes, languages and fidelity only desktop source, events and integrations nothing), and marks 34 AgentVerse routes as behind the E0005 proxy. So scapes, events, fidelity and languages need either edits to the adopted desktop or AURORA's own client served by that proxy (inference, not run); ifcheck.py caught 6 of 6 planted defects. It proves each line declares the interface, not that the interface is sufficient; none was called.
Evidence (run): bench/r002/wd91c/run.sh
