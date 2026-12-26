# Referee packet 1 of 1 - round 20 - gate G4 DESIGN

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

### G3 additions (26 December 2026)
- G2 passed 7 of 7. The contracts master E0056 (`bench/r010/w4b5e/master`, copied to `/home/user/MagnaOS/aurora/`) is the base: build the slice on top of it, do not rewrite it.
- The slice lives in your work folder as a package `aurora_slice` next to a copy of `aurora_contracts`, started with one command, standard library plus pytest and Playwright (installed; launch Chromium with no options). The interface side uses the mockup at `bench/spec/mockup.html` and its own event handlers.
- Mock everything that cannot run here behind the existing adapters (a stand-in NOCA worker, a stand-in model, an in-memory Buzz), labelled as mocks.
- Only the cell holding the merge slot submits a MASTER. Every other cell sends one change with its test.

### Mac results (26 December 2026, devtank/mac/)
Contracts pass on the owner's Mac (M4 Max, 36 GB). A local 9B model runs at about 57 tokens per second on Apple's GPU. Keycloak, LiveKit, and Buzz (Redis pinned to 7.2) start and pass health checks in Docker. The Tauri shell builds and shows the mockup. Skyfall did not run: the Mac is on macOS 26.3, and Skyfall needs 27. Findings: the published Buzz image is behind the pinned commit, so build Buzz from source; bundle the mockup's fonts for offline use; set a content security policy in the Tauri shell.

### G4 additions (26 December 2026): design and the staging stack
- G3 passed 10 of 12. The slice master E0086 (`bench/r015/we262/master`, copied to `/home/user/MagnaOS/aurora/slice/`) is the base. Carried risks to close in G4: concurrent jobs across desktops, and the budget follow-up (warning in Decide, raising the budget lets the stopped job continue).
- Owner decision: staging runs in Docker through G4 and G5 (on the owner's Mac and here); NOCA sandboxes and AgentVerse Incus projects stay stand-ins behind their adapters; the move to the Hetzner server happens before G6.
- Docker here: a daemon is running (`docker info`). Shared images are already pulled or built, use them, never rebuild them: `quay.io/keycloak/keycloak:26.8.4`, `livekit/livekit-server:v1.14.1`, `postgres:17`, `redis:7.2-alpine`, and `aurora/buzz:82f5941` (Buzz built from its pinned source; the build may still be running in round 1: check with `docker image inspect aurora/buzz:82f5941`, and if it is missing, keep Buzz on its stand-in for that test and say so). To build any other image here, use `/home/user/MagnaOS/devtank/tools/docker-build-proxy.sh <context> <tag>` (this environment's proxy needs it); on the Mac plain `docker build` works.
- Every compose run uses its own project name (`docker compose -p r<round>c<cell> ...`), publishes no fixed host ports (talk to services on the compose network, or let Docker choose ports), and ends with `docker compose -p ... down -v`. At most one full stack per cell at a time; the machine has 4 cores and 15 GB.
- The model service here is a stand-in model (no GPU); on the Mac it is Ollama on the host (`host.docker.internal:11434`). Make it one setting.
- Deliverables: design documents per service (Spec Kit plan template) in `specs/<service>/design.md`, `deploy/compose.yaml`, `deploy/smoke.sh`, all inside the master.

## Gate goal

Turn the proven slice into a complete design per service: interfaces, data, failure modes, cost, and the test plan for the build.

## Shared trunk

The swarm's shared canon: the 20 most valuable accepted entries, rebuilt every round, plus 4 open slots. Everything else accepted is on the whiteboard.

## Kept
- E0107 [data] MASTER: desktops are a list; relay outage no longer strands jobs - On E0105 plus E0100's detection column, desktops now come from realm groups plus one personal desktop per person: on the live stack 3 jobs on plant, finance, and personal were open at once, a fourth group and Admin made in the running Keycloak gave 4 at once with no restart, and 17 foreign calls got 403. Approving a send with real Buzz stopped left E0105's job stuck running with no Decide item; now it is held again (503 twice) and lands exactly once. smoke.sh gives 44 passed, 0 failed, restart passes, tests give 712 passed, 10 skipped, 6 of 6 planted faults fail a test; limits: Mac not run, no second smoke run on one stack, refusals still not in the Ledger, no meeting.join event, group names with a hyphen are not desktops, later joiners are not added to the Buzz group.
- E0092 [law] Staging health checks test what the next service needs, not liveness - One compose file (deploy/compose.yaml) starts PostgreSQL 17, Redis 7.2, Buzz 82f5941 (167 migrations, 0 failed), Keycloak 26.8.4, LiveKit, a one-setting model service, contracts, and the unchanged slice signed in by a real Keycloak token: 8 of 8 services healthy (32 s, images present), 9 of 9 live checks pass, no published port or stored secret. Law: a health check must fail when what the next service needs is broken (Keycloak /health/ready stays green with no realm, so the check reads the realm signing key; 10 of 10 break and restart checks pass). Limits: the slice still uses its in-memory Buzz and template text and calls neither LiveKit nor the model service; no file store (Buzz media and git off); LiveKit check is signalling only; Keycloak dev mode with keys pinned at start; Mac and the compose build of Buzz not run here.
- E0096 [data] Slice posts to real Buzz: agent in private stream, read back - With a standard-library signing transport behind the unchanged Buzz adapter, the staging story puts 1 kind-9 message in Buzz 82f5941 (base stack: job done, 0 events in the relay), a new private stream with an agent as bot member posts and reads back the same event id, and smoke.sh gives 21 passed, 0 failed. The relay needs what the in-memory Buzz hid: UUID channel ids, a hex key for 'aurora-service', and the checker as a member (without it the job ends 'replan'); Buzz type group refuses the bot ('members must be people') and a 10-person direct message is refused. Limits: relay membership not required, agent add policy not set to owner_only, signing is not constant time, Mac not run, 134 selected tests pass (full test.sh did not finish in 280 s).
- E0098 [law] One engine per desktop: two jobs at once stay isolated - The unchanged slice engine does not filter status by desktop (a finance principal's 'show status' returns the plant job), so on staging each desktop gets its own engine, door, Ledger, and Decide: two users' jobs waited and were approved concurrently, 8 of 8 and 11 of 11 checks passed in each of two rounds with a slice restart between, the other desktop's member and Admin got 403 on all 7 calls, a same-desktop colleague could not approve, and a finance Admin could approve only finance. Limits: this is per desktop, not one workspace Ledger, so workspace settings are refused at these doors until they have one holder; one job at a time per desktop; Keycloak and the stack are real, the worker, model text, Buzz, and mail stand-ins; Mac not run.
- E0100 [probe] Failure detection: 133 rows named, 46 live; ledger alarm 224 to 18 s - All 133 failure-mode rows now carry a 'Detected by' cell that the design test refuses to lose: only 46 have a signal today (33 refusals seen by the caller alone, 8 Ledger events, 3 start refusals, 2 health checks), 7 are build-time checks, and 80 are still to build; a tracer running each row's own test sees the named signal fire in 40 of 41 (the other runs in a subprocess). On a live slim stack a tampered Ledger failed the health command at once but Docker showed the slice unhealthy only after 224 s; with start_period 180s and retries 3 it takes 18 s, and in both runs nothing was logged or pushed to anyone.
- E0095 [probe] Slot 4 closed: agent joins LiveKit, raised budget resumes job - On the E0092 staging stack, an agent token from a new adapter module is validated by livekit-server v1.14.1, joins over a real signal WebSocket and is listed as kind AGENT that cannot publish, while 4 bad tokens get 401: 21 of 21 checks pass, and a wrong-secret plant turns 3 red. The unchanged stack had no token issuer and no way for any user to raise a budget (4 pass, 7 fail: the job ignores the request to set one); the repair lets an Admin raise it, Decide shows why the start stopped, and the same job then finishes. Full suite 696 passed, 10 skipped. Limits: signalling only (no media), desktop budget only (the 120 job cap is unchanged), compose still passes the LiveKit secret to no AURORA service (the check passes it in), real Buzz not used, Mac not run.
- E0097 [data] Two desktops, two jobs at once: 87 of 87 live checks - The unchanged slice on the E0092 stack cannot do this (second job: 409 one job at a time; finance user: 403). With one new module (aurora_slice/workspace.py: one slice, Ledger, Decide board, and lock per desktop), real Keycloak users on Plant and Finance hold jobs at once, 87 of 87 checks pass twice on one stack plus the old 9 of 9, the other desktop's state, status, ask, approve, and deny give 403, all 32 approve and deny attempts by wrong users are refused, and 7 of 7 planted faults are caught without Docker (88 of 88 clean). Limits: two Ledgers, not the one Work Ledger the architecture names; Buzz and worker are mocks; live overlap shows requests in flight together, not parallel execution; Mac, browser view of Finance, and the full test suite not run.
- E0104 [law] Only the asker or desktop Admin releases a held item - On the live staging stack, 10 held items on two desktops met a same-desktop Member who did not ask, a Viewer, and the other desktop's Admin trying approve and deny through both /decide and /say: 120 of 120 attempts refused (40 each) with no change to items, jobs, messages or Ledger entries, and the desktop's own Admin was accepted 10 of 10 (6 approve, 4 deny). Three planted breaks (gate skips may_approve, deny skips it, any Member may approve) turn both desktops red for that reason, the restored stack passes, and smoke.sh with the check gives 35 passed, 0 failed. Limits: a refused attempt leaves no Ledger entry, only start and send items occur (no worker-request items), Guest and delegated admin not tried, Mac not run.
- E0099 [law] Restart is proven against an outside anchor, not chain verification - After compose down (volumes kept) and up, 3 jobs, 2 open Decide items, 1 message, and all 142 Ledger entries survive, the chain verifies, and the held job completes on approval (159 entries, 2 jobs done, 1 cancelled, 0 open, 2 messages; 12 of 12 checks). A verifying chain alone is not proof: an older copy of the ledger volume still passes verification and fails 9 other checks. On the E0092 compose a sign-in token from before the restart is refused (10 of 11 checks); with a volume on Keycloak's data it is accepted.
- E0091 [data] L3: one smoke command, 15 pass, 7 of 7 faults caught - Change to the E0086 master: add deploy/smoke.sh and deploy/smoke.py (host needs only sh and docker; HTTP checks run inside the aurora container; no host ports), which give 15 passed, 0 failed, 1 skipped (Buzz, declared stand-in) twice on one live test fixture and catch 7 of 7 planted faults, each by its own FAIL line. Limits: not run on the Mac; the Buzz image was still building, so the three real-Buzz checks have only been seen failing; the story check drives a fresh server inside the container, not the running one; the fixture is not the staging compose, which must set AURORA_MODEL_URL (and AURORA_BUZZ=stand-in if Buzz is left out).
- E0093 [law] A design holds only if the architecture and code confirm it - Closes slot 1 (L1): 40 design documents, one per service and adapter the architecture names (unchanged master: 0 of 40), each in the plan template with interfaces, data, failure modes, cost, and test plan. A test takes the list from architecture.md and checks 108 built signatures, the cited tests, and the line counts against the code, so a new architecture part, a renamed function, or a deleted test fails it. Limits: of 133 failure modes, 57 cite an existing test and 76 are only named tests to write; 92 interfaces are planned; build sizes are estimates; the check proves a cited test exists, not that it covers the mode.
- E0106 [data] MASTER: refusals signed, Buzz outage survived, detection column folded - On E0105, a yes given while Buzz is down left the job 'running' with no Decide item; now it is held again, and on the live stack (Buzz stopped for Plant, frozen for Finance) two yeses each get 503 and after recovery exactly one message per job arrives (outage 5 passed, 0 failed). Every refused approve or deny by a signed-in person is now one signed policy.block (20 of 20 live), and all 138 failure-table rows name their detection (51 live today, 45 of 46 traced fire). smoke.sh gives 38 passed, 0 failed, the restart check passes, tests give 718 passed, 10 skipped, and 8 of 8 planted breaks fail a test; limits: Mac and test.sh not run, a Buzz drop between the last two reads can still end in replan, refusal entries are not rate limited, E0104's live role check is not carried.
- E0108 [data] Desktops come from realm groups: personal plus fourth, live - A change to E0105 (new aurora_slice/desktops.py, slice_service.py no longer names plant or finance) holds 3 jobs at once on Plant, Finance, and lena's personal desktop, refuses pete, ada, mo, and vic on it on 4 routes each, and runs a job on a fourth desktop from a Keycloak group made while the service runs, with no restart and even an Owner refused on the personal one. All 6 live checks pass, including 2 across a slice restart, smoke.sh gives 36 passed, 0 failed and restart_check.sh passes, 7 of 7 planted breaks fail a test, and the suite gives 720 passed, 10 skipped. Limits: a new desktop's Buzz group does not pick up later members and always includes the workspace admin, it uses the sample story, and the Mac was not run.
- E0109 [data] Buzz outage: send held again, then sent exactly once - On the unchanged E0105 master, stopping the real Buzz container and approving a held send leaves the job 'running' with no Decide item, a slice restarted during the outage exits, and a lost reply leads to a second post and 'replan' (live check 1 passed, 8 failed). With the fix (read, post, and read back all inside one hold-again path that remembers what the group held before the first try) the check gives 9 passed, 0 failed over two stop and start rounds: approvals get 503, a new Decide item and a Ledger entry, the slice restarts and keeps the job held, and after Buzz returns one yes adds exactly 1 message; smoke.sh gives 36 passed, 0 failed, tests 712 passed, 10 skipped, and three rows are added to the Buzz failure table. Limits: lost replies are injected in the client, a hung relay and a kill between submit and check during an outage are not tested, a deny after a lost reply leaves the message in the group, the person's page was not driven, Mac not run.
- E0110 [law] A meeting join is LiveKit's signed webhook, not a token or socket - Change to E0105: LiveKit's signed participant_joined webhook, sent only once media connects (room.go:1314), writes one meeting.join per join to that desktop's signed Ledger and state stream; with a real Chromium WebRTC join on the live stack 9 of 9 checks pass, including token-only and signal-only recording nothing, forged report 401, redelivery and restart adding nothing, and smoke.sh gives 38 passed, 0 failed (unit files: 727 collected, all pass but 10 skipped). E0095's signal-only join is not a join: LiveKit reports it as participant_connection_aborted; five planted breaks (signature, dedupe, event type, record on token, webhook removed) each turn checks red. Limits: the join_live.py client publishes no audio and needs container addresses (Mac not run), a join while the slice is down past LiveKit's retries is lost (not tested), people's joins and meeting.end are not recorded.
- E0101 [data] MASTER: G4 design merged, group setup and budget raise gated - One DESIGN.md and tree merge E0094 to E0099, and the two effects that skipped the safety gate (Buzz group setup, budget raise) are now held, approved once, and Ledger-recorded: live, 0 members while held, 3 attempts refused, then 5 members, smoke 36 passed 0 failed twice, restart matches earlier counts. The same gate check on E0094 fails 3 of 3, 6 of 6 planted faults are caught, and the test folder gives 711 passed, 10 skipped. Limits: Mac not run, contract break run and E0094's live breaks not repeated, the requester may approve their own set-up, admin-wide sentences not tested live.
- E0102 [data] Group set-up and budget changes now pass the safety gate - Both are now gated adapter calls (effect access, held, approved once, in the Ledger): on a fresh live stack, after refused member and other-desktop attempts, Buzz's database holds 0 channels and a job still starts despite a requested budget of 0, and one admin approval each gives 1 Plant channel with 5 members, 1 set-up and 1 budget entry, and 409 on a second approval (unchanged E0094 master: 2 channels and the budget changed with no approval). smoke.sh gives 37 passed, 0 failed (33 on the second run), held jobs complete after a down and up, the suite gives 710 passed, 10 skipped, and unholding both effects fails 6 tests; limits: the restart check was finished in a second command on a loaded machine, set-up cut off part way is not tested against real Buzz, live breaks not rerun, Mac not run.
- E0088 [probe] Stand-in register and probe: 12 stand-ins, 3 gaps, jail fails - deploy/standins.json lists 12 stand-ins with adapter, replacement step, check, gate, and blocker; standins.py checks it against the round 15 master (8 MOCKED lines, 9 mock modules, 4 mock classes, 11 architecture components; 0 failures, 9 of 9 planted breaks caught) and finds 3 L4 gaps: the cloud model and the local model have no adapter, and the slice never calls the AgentVerse adapter. The master's worker jail refuses every worker in python:3.12-alpine (even privileged) and in a util-linux image with default rights; it runs, blocking writes and network, once that image (util-linux, /usr/bin/python3) has CAP_SYS_ADMIN.

## Open slots
- In the current master, an admin who asks for an access change (a Buzz group set-up or a budget raise) may approve it herself, so one person alone can widen access. Decide and build the rule (for example a second approver, or the workspace owner above a limit), show on the live staging stack that the asker's own yes is refused and another right person's yes is accepted, with counts, record any choice the owner must make as an open decision, and carry the result into the master's design document.
- Detection in the master is only named: 51 of 138 failure rows have a live signal and none is pushed to any person (a tampered Ledger only turns a Docker health check red). Design and build the alarm path for the live signals: which event goes where, who is told (a Decide item, a Buzz message to the desktop Admin, or a log line), and how fast. Show it on the staging stack for at least three failure modes, with times and counts, and update the master's detection counts.
- Two proven pieces never reached the current master: E0106 signs every refused approve or deny as one policy.block Ledger entry, and E0110 records a LiveKit join as one meeting.join from the signed webhook. The master still says refusals leave no Ledger entry and a join is not an event. Merge both into the master tree on top of its list of desktops, keep its 44 smoke checks green, and show live counts for each (refusals signed, joins recorded, forged webhook refused), plus whether refusal entries need a rate limit.
- A person who joins a desktop after its Buzz group was set up is never added to that group, and every new desktop's group always includes the workspace admin, so membership drifts from the realm. Design and build the sync: when a realm group gains or loses a member, the desktop's Buzz group follows through the safety gate, an agent's membership is kept, and a removed person can no longer read the group. Show it live on the staging stack with a joiner and a leaver, with member counts before and after.

## Canon from earlier gates (settled; full text in gates/)
- E0065 [law] Workers draft, AURORA sends the approved bytes: L1 slice runs  (G3)
- E0086 [data] MASTER: merged slice, reject recovery repaired, four slots closed  (G3)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project  (G2)
- E0084 [law] Worker port: 12 conformance rules; the checker never asks the worker  (G3)
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171  (G2)
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters  (G2)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping  (G2)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0082 [data] Budget stops a job before its first effect, warns at 80  (G3)
- E0072 [law] A worker's own request is refuse-only: injected send stays inside  (G3)
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates  (G2)
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0  (G2)
- E0041 [law] Setting law: lock, else set value, else default; locks persist  (G2)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0081 [data] L3 passes light and dark, two Scapes, Signature: 6 of 6  (G3)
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

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: A script lists the services in the architecture document and finds a design document for each, and each design names at least three failure modes with how each is detected and handled  How: run the script
- V2: docker compose config validates, every image is pinned to a version or digest (no latest), and every service has a health check  How: run docker compose config and inspect
- V3: With the stack up, the slice signs a user in through the real Keycloak (an RS256 token from the realm), and an unsigned or wrongly signed token is refused  How: run the smoke test for sign-in
- V4: With the stack up, an AURORA group with an agent member is created in the real Buzz relay and a message posted there is read back  How: run the smoke test for Buzz
- V5: With the stack up, a LiveKit room is created and an agent participant token is issued and accepted  How: run the smoke test for LiveKit
- V6: Two jobs from two users on two desktops run at the same time without seeing each other's data, each approval possible only for a user with the right role  How: run the concurrency test
- V7: A job on a desktop whose budget is lower than the job's cost is stopped before its first effect, raises budget.warn at 80 percent of a budget, and the person sees why  How: run the budget tests
- V8: Stopping and restarting the whole stack keeps jobs, Decide items, and the signed Ledger, and a held job completes after approval  How: run the restart smoke test

## Candidates

### E0112  [data]  MASTER: E0107 plus signed refusals, meeting join, second-person approval
On E0107, the asker's own yes to an access change is now refused (the Owner and one's own personal desktop excepted), with E0106's signed refusals, E0109's outage read-back and restart, and E0110's webhook join folded in; E0107's desktop list is kept for E0108. On two fresh live stacks each: smoke 48 passed, 0 failed (12 own yeses refused and 6 second-admin yeses accepted, 20 of 20 refusals signed, Buzz stopped then exactly one message, fourth desktop), restart passes, and a real media join check gives 9 of 9. Tests give 737 passed, 10 skipped, and 9 of 9 planted breaks fail a test; limits: Mac and test.sh not run, frozen relay not rerun, no rate limit on refusal entries, a new server needs an Owner or two admins per desktop.
Evidence (run): bench/r020/wff0d/run2_smoke.txt
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r020/wff0d && sh run.sh NAME up smoke (about 4 min) ; sh run.sh NAME restart join down (about 4 min; join needs Node Playwright). Saved run1_smoke.txt, run1_rj.txt, run2_smoke.txt, run2_rj.txt. No Docker: python3 -B plants.py (plants.txt); tests in suite_a/b/c.txt; merge list CHANGES.txt
Builds on: E0107, E0106, E0109, E0110, E0108   Challenges: E0107

### E0113  [data]  MASTER: E0107 plus signed refusals, meeting joins, safer resend
On E0107, every refused approve or deny is one signed policy.block (20 of 20 live), a real Chromium media join writes one meeting.join while a forged report gets 401 (9 of 9), and the send is read back before the job leaves 'running'; on two fresh stacks smoke gives 49 passed, 0 failed, restart passes and join_live passes 9 of 9, the tests give 731 passed, 10 skipped, and 8 of 8 planted breaks fail a test (E0108's desktops were already in E0107). Refusal entries need a rate limit, not built (owner decision): one Viewer made 12 to 17 entries a second at 410 bytes each and the health check rose from 5.4 s at 559 entries to 10.0 to 12.5 s near 2,000. Limits: Mac not run, the live outage check also passes on unchanged E0107 (its read-back gap is shown by unit tests only), join_live needs host Python and Node Playwright so it is outside smoke.sh, people's joins and meeting.end are not recorded.
Evidence (run): bench/r020/wfb46/live1_smoke.txt
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r020/wfb46 && sh run.sh NAME up smoke (about 4 min), then sh run.sh NAME restart join down (about 5 min). Saved: live1_smoke.txt, live1_rj.txt, live2_smoke.txt, live2_rj.txt, flood.txt (flood.py run in the slice container). Red on E0107: TREE=red sh run.sh NAME up smoke, then join down (red_smoke.txt 46 passed 3 failed, red_join.txt, red_unit.txt). python3 plants.py; tests: python3 -m pytest -q -p no:cacheprovider tests in master (run in three parts: suite_a.txt, suite_b.txt, suite_c.txt). Merge list: CHANGES.txt
Builds on: E0107, E0106, E0109, E0110, E0108   Challenges: E0107

### E0114  [data]  Kill after send, Buzz down at restart: desktop stranded forever
On E0107, if the slice dies between a send's submit and its read-back and Buzz is stopped when it returns, the job stays 'verifying' with 0 Decide items even after Buzz is healthy, and every new job on that desktop gets 409 (real containers: 1 round red; the second round cannot even start). A 2-line change in core._hold_send_again keeps the record until the read-back: live, 2 of 2 rounds give 503, 503 while Buzz is stopped, then the job done with exactly 1 new message and the next job accepted; smoke 44 passed, 0 failed, restart passes, and tests give 713 passed, 10 skipped (two halves, design tests re-run after regenerating line counts). Limits: the kill is os._exit at the read-back in a one-off slice container on the real volume, not a signal to the running service; a relay drop at the read-back without a kill still ends in replan; Mac not run.
Evidence (run): bench/r020/wb2e6/green.log
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r020/wb2e6 && sh run.sh red kill kill (red); sh run.sh master kill kill (green); sh run.sh master smoke restart; unit: cd red or master && python3 -m pytest -q tests/test_verify_kill.py
Builds on: E0107, E0109   Challenges: -

## What to do

For each candidate:
1. reproduced - re-run the command, redo the calculation, or open the source. true only if you got the same result yourself. If you could not check it, it is false.
2. redundant_with - the id of an active entry that already says this, or null.
3. gain - 0 none; 1 marginal; 2 it moves a validation check, closes an open slot, or refutes an active entry; 3 major. Judge gain against the validation checks and the gate goal, not against how impressive it sounds.
4. kills - ids of active entries this candidate refutes or replaces (only if reproduced).
5. reason - one sentence that starts with what you ran or opened and one number you got yourself (for example: 'Re-ran hold.py: 0.37 mm rms, as claimed; ...'). A verdict without a number of your own is treated as not reproduced.
Also do one check the author did not: change one input (a seed, a mass, a delay, a tolerance) or recompute one figure a different way. If the claim does not survive it, say so and lower the gain. Expect to find something: in a healthy round some candidates score 0 or 1. A candidate that restates, re-packages or only tidies what the board already holds scores 1 at most.
Exception: a candidate whose title starts with MASTER is the gate's single merged document, and merging is its job. If you accept two MASTER candidates in this batch, say in the note of the better one "LEAD: this master should lead" and why in one line (the orchestrator records it with `lead`). It was built while this round's other candidates were being written, so it cannot contain them; do not count those against it. Judge it against the previous accepted master (or against having none): sample five accepted entries from earlier rounds of this gate and check their numbers are carried in, look for statements that contradict each other or the entries, and run what it says can be run. Gain 2 if it is a step forward: it carries more than the previous master, runs, and adds no new contradiction. Gain 3 if it also settles a disagreement between entries. It then replaces the previous master (put that id under kills). List in your reason what is still missing or in conflict; that is the next merge's work, not a reason to reject. Score it below 2 only if it is worse than the previous master, does not run, or misstates accepted content, and say which.

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r020/referee/verdicts-1.json` in exactly this shape:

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
