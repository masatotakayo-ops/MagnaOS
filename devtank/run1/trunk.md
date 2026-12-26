# Trunk - gate G4 DESIGN, after round 17

The swarm's shared canon: the 20 most valuable accepted entries, rebuilt every round, plus 4 open slots. Everything else accepted is on the whiteboard.

## Kept
- E0092 [law] Staging health checks test what the next service needs, not liveness - One compose file (deploy/compose.yaml) starts PostgreSQL 17, Redis 7.2, Buzz 82f5941 (167 migrations, 0 failed), Keycloak 26.8.4, LiveKit, a one-setting model service, contracts, and the unchanged slice signed in by a real Keycloak token: 8 of 8 services healthy (32 s, images present), 9 of 9 live checks pass, no published port or stored secret. Law: a health check must fail when what the next service needs is broken (Keycloak /health/ready stays green with no realm, so the check reads the realm signing key; 10 of 10 break and restart checks pass). Limits: the slice still uses its in-memory Buzz and template text and calls neither LiveKit nor the model service; no file store (Buzz media and git off); LiveKit check is signalling only; Keycloak dev mode with keys pinned at start; Mac and the compose build of Buzz not run here.
- E0088 [probe] Stand-in register and probe: 12 stand-ins, 3 gaps, jail fails - deploy/standins.json lists 12 stand-ins with adapter, replacement step, check, gate, and blocker; standins.py checks it against the round 15 master (8 MOCKED lines, 9 mock modules, 4 mock classes, 11 architecture components; 0 failures, 9 of 9 planted breaks caught) and finds 3 L4 gaps: the cloud model and the local model have no adapter, and the slice never calls the AgentVerse adapter. The master's worker jail refuses every worker in python:3.12-alpine (even privileged) and in a util-linux image with default rights; it runs, blocking writes and network, once that image (util-linux, /usr/bin/python3) has CAP_SYS_ADMIN.
- E0091 [data] L3: one smoke command, 15 pass, 7 of 7 faults caught - Change to the E0086 master: add deploy/smoke.sh and deploy/smoke.py (host needs only sh and docker; HTTP checks run inside the aurora container; no host ports), which give 15 passed, 0 failed, 1 skipped (Buzz, declared stand-in) twice on one live test fixture and catch 7 of 7 planted faults, each by its own FAIL line. Limits: not run on the Mac; the Buzz image was still building, so the three real-Buzz checks have only been seen failing; the story check drives a fresh server inside the container, not the running one; the fixture is not the staging compose, which must set AURORA_MODEL_URL (and AURORA_BUZZ=stand-in if Buzz is left out).
- E0093 [law] A design holds only if the architecture and code confirm it - Closes slot 1 (L1): 40 design documents, one per service and adapter the architecture names (unchanged master: 0 of 40), each in the plan template with interfaces, data, failure modes, cost, and test plan. A test takes the list from architecture.md and checks 108 built signatures, the cited tests, and the line counts against the code, so a new architecture part, a renamed function, or a deleted test fails it. Limits: of 133 failure modes, 57 cite an existing test and 76 are only named tests to write; 92 interfaces are planned; build sizes are estimates; the check proves a cited test exists, not that it covers the mode.

## Open slots
- The staging slice still talks to an in-memory Buzz. With the real Buzz 82f5941 container on the compose network, create an AURORA group that has an agent as a member, post a message into it through the slice's Buzz adapter, and read the same message back from the relay. Remember Buzz's group type refuses agents and direct messages cap at 9 members, so say which Buzz object you used and why. Save the command and its output, and add it to deploy/smoke.sh.
- No run yet shows two jobs at once. Start two jobs from two different users on two different desktops (for example Plant and Finance) against the staging stack at the same time, and show with saved output that neither job, its Ledger entries, nor its Decide items are visible to the other user, and that each held approval can be given only by a user whose Keycloak role covers that desktop, while the other user is refused.
- The restart check only shows one job record surviving a slice restart. Bring the whole compose stack down without removing volumes and back up, then show that jobs, open Decide items, and the signed Ledger chain all survive with the chain still verifying, and that a job held for approval before the restart completes once it is approved after. Save before and after counts for each.
- LiveKit is checked for room create, list, and delete, but no agent joins. Issue a participant token for an agent identity from the slice or its LiveKit adapter, have it accepted by the running livekit-server v1.14.1 (a real join or a server-side validation call), and show a wrongly signed agent token refused. Also confirm the budget follow-up end to end on staging: a job over its desktop budget stops before its first effect, Decide shows the reason, and raising the budget lets it continue.

## Canon from earlier gates (settled; full text in gates/)
- E0065 [law] Workers draft, AURORA sends the approved bytes: L1 slice runs  (G3)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project  (G2)
- E0086 [data] MASTER: merged slice, reject recovery repaired, four slots closed  (G3)
- E0084 [law] Worker port: 12 conformance rules; the checker never asks the worker  (G3)
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171  (G2)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters  (G2)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0072 [law] A worker's own request is refuse-only: injected send stays inside  (G3)
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping  (G2)
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates  (G2)
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0  (G2)
- E0041 [law] Setting law: lock, else set value, else default; locks persist  (G2)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0081 [data] L3 passes light and dark, two Scapes, Signature: 6 of 6  (G3)
- E0082 [data] Budget stops a job before its first effect, warns at 80  (G3)
- E0064 [data] L3 slice passes in Chromium: 11 events, bell, glow, sweep  (G3)
- E0049 [probe] Spec Kit analyze: 372 contradictions in E0047, fixed master gives 0  (G2)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (G1)
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (G1)
- E0020 [data] MASTER: licences by path:line; NOCA service archives block sale  (G1)
- E0021 [data] Settings split: 8 of 92 held by adopted parts today  (G1)
- E0024 [law] Device Bridge law: desktop agents need an AURORA service on-device  (G1)
- E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail  (G1)
- E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable  (G1)
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour  (G1)
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL  (G1)
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects  (G1)
- and 30 more, listed in the gates/ canon files
