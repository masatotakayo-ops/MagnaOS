# Referee packet 1 of 1 - round 16 - gate G4 DESIGN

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
(nothing accepted yet)

## Open slots
- (none recorded - find the weakest point of the kept lines)

## Canon from earlier gates (settled; full text in gates/)
- E0065 [law] Workers draft, AURORA sends the approved bytes: L1 slice runs  (G3)
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project  (G2)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171  (G2)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0084 [law] Worker port: 12 conformance rules; the checker never asks the worker  (G3)
- E0072 [law] A worker's own request is refuse-only: injected send stays inside  (G3)
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping  (G2)
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters  (G2)
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates  (G2)
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0  (G2)
- E0041 [law] Setting law: lock, else set value, else default; locks persist  (G2)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0086 [data] MASTER: merged slice, reject recovery repaired, four slots closed  (G3)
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
- E0063 [data] L2: signed Work Ledger records every state change; 8 silent operations closed  (G3)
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

### E0088  [probe]  Stand-in register and probe: 12 stand-ins, 3 gaps, jail fails
deploy/standins.json lists 12 stand-ins with adapter, replacement step, check, gate, and blocker; standins.py checks it against the round 15 master (8 MOCKED lines, 9 mock modules, 4 mock classes, 11 architecture components; 0 failures, 9 of 9 planted breaks caught) and finds 3 L4 gaps: the cloud model and the local model have no adapter, and the slice never calls the AgentVerse adapter. The master's worker jail refuses every worker in python:3.12-alpine (even privileged) and in a util-linux image with default rights; it runs, blocking writes and network, once that image (util-linux, /usr/bin/python3) has CAP_SYS_ADMIN.
Evidence (run): bench/r016/w3f93/
How to check: cd /home/user/MagnaOS/devtank/run1 && M=$PWD/bench/r015/we262/master A=$PWD/bench/spec/architecture.md && cd bench/r016/w3f93 && python3 -B standins.py $M deploy/standins.json --arch $A && python3 -B breaks.py $M $A && sh jail.sh  (jail.sh builds r16c001/jail:1 from img/ if absent; saved: standins.out, breaks.out, jail.out; readable list: deploy/STANDINS.md)
Builds on: E0086, E0084   Challenges: -

### E0089  [probe]  stackprobe: compose health checks must go red with no service
stackprobe.py applies static L2 rules to a compose file, runs each health check with no service present, then freezes each live service: the reference checks for Keycloak, LiveKit, Redis 7.2 and Postgres 17 pass the empty and freeze tests (4 of 4), and it catches planted `true`, `|| exit 0`, curl in the Keycloak image (which has no curl or wget) and a pid-file check that stays green while Postgres is frozen. pg_isready stays green with a wrong user, and Buzz's own compose file at the pinned commit also needs an S3 service (pgsty/silo), which is not among the shared images. The Buzz, slice and model checks were not run: aurora/buzz:82f5941 was still missing.
Evidence (run): bench/r016/w8aac/stackprobe.py
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r016/w8aac; python3 stackprobe.py good.yml --live -p <name> (4 FAIL, all missing_role because it is a partial stack; good.out); python3 stackprobe.py bad.yml (16 FAIL, bad.out); python3 stackprobe.py frozen.yml --live -p <name2> (FREEZE_PASS, frozen.out). Tools per image: tools_in_images.txt. S3 need: bench/buzz/deploy/compose/compose.yml lines for minio. The probe stops containers but deletes none.
Builds on: E0086   Challenges: -

### E0090  [data]  43 design documents for every service and adapter, code-checked
On the G3 master, one generator writes a plan-template design.md for 25 AURORA services and 18 adapters (interfaces, data, failure modes, cost, test plan), covering all 55 features; built interfaces are read from the code, and 151 tests pass with 10 skips (design, spec, adapter, and drift tests only). The new test catches 10 of 10 planted source breaks that the three old test files all miss. Limits: build costs are judgment estimates, proposed interfaces are unbuilt, the failure checks are not yet written, and the test checks structure and code references, not design quality; the full suite was not run.
Evidence (run): bench/r016/w29f7/run.out
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r016/w29f7 && sh run.sh   (about 3 minutes; rebuilds master from r015/we262, runs the tests, then the 10 breaks). Merge steps: CHANGES.txt
Builds on: E0086   Challenges: -

### E0091  [data]  L3: one smoke command, 15 pass, 7 of 7 faults caught
Change to the E0086 master: add deploy/smoke.sh and deploy/smoke.py (host needs only sh and docker; HTTP checks run inside the aurora container; no host ports), which give 15 passed, 0 failed, 1 skipped (Buzz, declared stand-in) twice on one live test fixture and catch 7 of 7 planted faults, each by its own FAIL line. Limits: not run on the Mac; the Buzz image was still building, so the three real-Buzz checks have only been seen failing; the story check drives a fresh server inside the container, not the running one; the fixture is not the staging compose, which must set AURORA_MODEL_URL (and AURORA_BUZZ=stand-in if Buzz is left out).
Evidence (run): bench/r016/w8495/run.log
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r016/w8495/run.sh (about 3 minutes; on a running staging stack: sh deploy/smoke.sh <project>)
Builds on: E0086   Challenges: -

### E0092  [law]  Staging health checks test what the next service needs, not liveness
One compose file (deploy/compose.yaml) starts PostgreSQL 17, Redis 7.2, Buzz 82f5941 (167 migrations, 0 failed), Keycloak 26.8.4, LiveKit, a one-setting model service, contracts, and the unchanged slice signed in by a real Keycloak token: 8 of 8 services healthy (32 s, images present), 9 of 9 live checks pass, no published port or stored secret. Law: a health check must fail when what the next service needs is broken (Keycloak /health/ready stays green with no realm, so the check reads the realm signing key; 10 of 10 break and restart checks pass). Limits: the slice still uses its in-memory Buzz and template text and calls neither LiveKit nor the model service; no file store (Buzz media and git off); LiveKit check is signalling only; Keycloak dev mode with keys pinned at start; Mac and the compose build of Buzz not run here.
Evidence (run): bench/r016/w4532/CHANGES.txt
How to check: cd bench/r016/w4532/master && sh deploy/up.sh r16ref && C='docker compose -p r16ref -f deploy/compose.yaml --env-file deploy/.env' && $C exec -T -e PW=$(grep STAGING deploy/.env | cut -d= -f2) slice python deploy/staging/up_check.py && python3 ../health_breaks.py r16ref; $C down -v; rm deploy/.env   (saved: up.txt, up_check1.txt, health_breaks.txt, buzz_migrations.txt)
Builds on: E0086, E0048, E0005   Challenges: -

### E0093  [law]  A design holds only if the architecture and code confirm it
Closes slot 1 (L1): 40 design documents, one per service and adapter the architecture names (unchanged master: 0 of 40), each in the plan template with interfaces, data, failure modes, cost, and test plan. A test takes the list from architecture.md and checks 108 built signatures, the cited tests, and the line counts against the code, so a new architecture part, a renamed function, or a deleted test fails it. Limits: of 133 failure modes, 57 cite an existing test and 76 are only named tests to write; 92 interfaces are planned; build sizes are estimates; the check proves a cited test exists, not that it covers the mode.
Evidence (run): bench/r016/w3cbf/master
How to check: cd bench/r016/w3cbf/master && python3 -B -m pytest -q -p no:cacheprovider tests/test_designs.py tests/test_specs.py  (10 passed, about 5 s); counts and plants in ../out/, latency: cd .. && python3 -B bench.py
Builds on: E0086, E0084, E0006   Challenges: -

## What to do

For each candidate:
1. reproduced - re-run the command, redo the calculation, or open the source. true only if you got the same result yourself. If you could not check it, it is false.
2. redundant_with - the id of an active entry that already says this, or null.
3. gain - 0 none; 1 marginal; 2 it moves a validation check, closes an open slot, or refutes an active entry; 3 major. Judge gain against the validation checks and the gate goal, not against how impressive it sounds.
4. kills - ids of active entries this candidate refutes or replaces (only if reproduced).
5. reason - one sentence that starts with what you ran or opened and one number you got yourself (for example: 'Re-ran hold.py: 0.37 mm rms, as claimed; ...'). A verdict without a number of your own is treated as not reproduced.
Also do one check the author did not: change one input (a seed, a mass, a delay, a tolerance) or recompute one figure a different way. If the claim does not survive it, say so and lower the gain. Expect to find something: in a healthy round some candidates score 0 or 1. A candidate that restates, re-packages or only tidies what the board already holds scores 1 at most.
Exception: a candidate whose title starts with MASTER is the gate's single merged document, and merging is its job. If you accept two MASTER candidates in this batch, say in the note of the better one "LEAD: this master should lead" and why in one line (the orchestrator records it with `lead`). It was built while this round's other candidates were being written, so it cannot contain them; do not count those against it. Judge it against the previous accepted master (or against having none): sample five accepted entries from earlier rounds of this gate and check their numbers are carried in, look for statements that contradict each other or the entries, and run what it says can be run. Gain 2 if it is a step forward: it carries more than the previous master, runs, and adds no new contradiction. Gain 3 if it also settles a disagreement between entries. It then replaces the previous master (put that id under kills). List in your reason what is still missing or in conflict; that is the next merge's work, not a reason to reject. Score it below 2 only if it is worse than the previous master, does not run, or misstates accepted content, and say which.

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r016/referee/verdicts-1.json` in exactly this shape:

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
