# Referee packet 1 of 1 - round 23 - gate G5 BUILD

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

### G5 additions (27 December 2026): build
- G4 passed 8 of 8. The base is master E0117 (`bench/r022/we0c1/master`, copied to `/home/user/MagnaOS/aurora/staging/`). Start every change from a copy of it.
- The job: turn the mockup (`bench/spec/mockup.html`) into the served AURORA interface on the staging stack, screen by screen, with every screen backed by a real service API or by a named stand-in behind an adapter. No hardcoded data on a screen that claims a live API.
- Order of work, most used first: Ask, Work, Decide, Ledger; the setup wizard; Settings; People, Groups, and Agents on Buzz; Meetings on LiveKit; the Admin center; then the rest of the 55 features, each at least as a stand-in with its gap stated.
- Open owner decision: the self-approval rule for access changes stays behind its setting, off by default. Do not build anything that depends on it being on.
- Keep the G4 Docker rules: shared images only, a unique compose project name per cell, no fixed host ports, one full stack per cell at a time, and every run ends with `down -v` in the same command.
- Brand on every served screen: Inter 500 and 600, DM Mono for data, no em dashes, no slashes in copy, the Oxford comma, and fonts served by the stack (no outside font hosts).
- The Mac run of the staging stack has not happened yet; keep the model service one setting (stand-in here, Ollama on the Mac).

## Gate goal

Build the services and the interface to the level this bench allows and test the build against the design and the mockup, screen by screen.

## Shared trunk

The swarm's shared canon: the 20 most valuable accepted entries, rebuilt every round, plus 4 open slots. Everything else accepted is on the whiteboard.

## Kept
(nothing accepted yet)

## Open slots
- (none recorded - find the weakest point of the kept lines)

## Canon from earlier gates (settled; full text in gates/)
- E0065 [law] Workers draft, AURORA sends the approved bytes: L1 slice runs  (G3)
- E0092 [law] Staging health checks test what the next service needs, not liveness  (G4)
- E0086 [data] MASTER: merged slice, reject recovery repaired, four slots closed  (G3)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project  (G2)
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171  (G2)
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters  (G2)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0098 [law] One engine per desktop: two jobs at once stay isolated  (G4)
- E0084 [law] Worker port: 12 conformance rules; the checker never asks the worker  (G3)
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping  (G2)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0096 [data] Slice posts to real Buzz: agent in private stream, read back  (G4)
- E0082 [data] Budget stops a job before its first effect, warns at 80  (G3)
- E0072 [law] A worker's own request is refuse-only: injected send stays inside  (G3)
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates  (G2)
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0  (G2)
- E0041 [law] Setting law: lock, else set value, else default; locks persist  (G2)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0115 [probe] One workspace chain anchors desktop chains; rollback and divergence caught  (G4)
- E0114 [data] Kill after send, Buzz down at restart: desktop stranded forever  (G4)
- E0095 [probe] Slot 4 closed: agent joins LiveKit, raised budget resumes job  (G4)
- E0097 [data] Two desktops, two jobs at once: 87 of 87 live checks  (G4)
- E0081 [data] L3 passes light and dark, two Scapes, Signature: 6 of 6  (G3)
- E0064 [data] L3 slice passes in Chromium: 11 events, bell, glow, sweep  (G3)
- E0049 [probe] Spec Kit analyze: 372 contradictions in E0047, fixed master gives 0  (G2)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (G1)
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (G1)
- E0020 [data] MASTER: licences by path:line; NOCA service archives block sale  (G1)
- and 50 more, listed in the gates/ canon files

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: Every screen in the screen inventory that claims a live API shows data that came from that API on the running stack: changing the data through the API changes the screen, and stopping the service turns the screen to a clear unavailable state, not stale or invented data.
- V2: The first-run setup wizard, driven in a browser from an empty stack, creates the workspace, the first Admin, at least two desktops, and the model setting, and a second person can then sign in through Keycloak and see only their desktops.
- V3: Settings is one place: a workspace setting changed in Settings (for example air-gapped mode or the model) takes effect on every desktop, is recorded once in the workspace chain, and survives a full stack restart.
- V4: Decide on the live stack: a held effect appears in Decide for the right person, approve and deny each change what happens downstream, and a person without the role sees no approve control and is refused by the API if they call it directly.
- V5: People, Groups, and Agents read from and write to Buzz on the live stack: a new group made in the interface exists as a private stream in Buzz, and a message posted by an agent appears in the group screen with its verified signature.
- V6: Meetings on the live stack: starting a meeting from the interface gives a working LiveKit room, an agent can join it, and the join shows in the meeting screen and in that desktop's Ledger.
- V7: The Admin center lists users, desktops, roles, and budgets from Keycloak and the services on the live stack, and an Admin change made there (a role, or a budget) is enforced by the API at once.
- V8: The interface switches language between English and Arabic on every served screen, with right-to-left layout in Arabic, no untranslated strings on core screens, and no layout overflow at 1280 by 800 and at phone width.

## Candidates

### E0118  [probe]  Screen inventory check: 8 of 128 served screens show server data
On a live E0117 stack, marking every server string shows server data on only 8 of 128 screens and panels, all mixed with mockup data (Work: 1 server job among 7 mockup cards); 120 are stand-ins, listed with features and reasons covering all 55. Of 3 typed Ask entry points only the home Ask bar reaches /say (the Ask window and command bar send nothing, /model/ask is never called), page load never calls /state, and the page asks fonts.googleapis.com plus 4 images that return 404. The judge fails 8 times when the bridge is switched to its broken mode and catches 8 of 8 planted inventory errors.
Evidence (run): bench/r023/w0d26/
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r023/w0d26 && sh run.sh && python3 inventory.py && python3 judge.py && python3 judge.py inventory.json measured_naive.json; python3 -m pytest -q -p no:cacheprovider test_judge.py   (about 4 minutes; needs docker and node playwright; expect 0 failures, then 8 failures, then 10 passed)
Builds on: E0117   Challenges: -

### E0119  [probe]  Screen inventory: 88 of 94 screens are mockup data on E0117
On E0117's live staging stack, 94 enumerated screens against the 55 features give 5 that show server data after an action, 1 input path (command bar to /say) and 88 stand-ins (15 with an existing route they never use); the page calls no API on load, so after a reload 0 screens show a waiting decision. Drift: 61 s and 133 s after Ask (two runs, mock-realm server) the page says job J1 is done while the server still holds it queued with D1 open. The base fails the check with 149 problems (no inventory); with it, 0 problems and 7 of 7 planted breaks caught.
Evidence (run): bench/r023/w5a30/INVENTORY.md
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r023/w5a30 && python3 check.py --breaks measured.json (seconds, saved live run); python3 drift.py (under 4 min, no Docker); full live re-measure: sh run_live.sh (about 8 min, stack down -v included) then python3 check.py measured.json
Builds on: E0117   Challenges: -

### E0120  [data]  L1: staging stack serves the interface; browser loads it clean
On E0117 the page needed a Bearer header no browser sends and linked Google Fonts; this change adds a Keycloak sign-in page with HttpOnly cookie and renewal, serves Inter 500 and 600 and DM Mono itself, and sets a same-origin content security policy. Headless Chromium on the live stack passes 17 of 17 (47 app windows, 12 themes, no console errors or warnings, 0 outside requests), 10 of 10 unit plants and 8 of 8 live plants go red, tests give 760 passed, 10 skipped, and smoke gives 60 passed, 0 failed in two runs (51, then the 9 workspace checks cut off by my time limit). Limits: 5 artwork files the mockup asks for are not in the spec bundle and are dashed boxes or blank stand-ins; no host port is published, so the check reaches the stack through a loopback forwarder to the container address (works on Linux, not on the Mac); screens still show mockup demo data; restart check, kill check, meeting join, and Mac not run.
Evidence (run): bench/r023/w3651/browser.txt
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r023/w3651 && sh live.sh browser (about 6 min, project r23c3, ends with down -v); sh live.sh plants (live_plants.txt); python3 -B plants.py (no Docker, plants.txt); sh live.sh smoke (smoke.txt, stops at its 400 s limit under load) then sh live.sh workspace (workspace.txt); cd master && python3 -B -m pytest -q -p no:cacheprovider tests/test_[a-l]*.py then tests/test_[m-z]*.py (suite_al.txt, suite_mz.txt). Diff against E0117: change.diff (fonts and licences are in master/aurora_slice/web/, from npm @fontsource/inter 5.2.8 and @fontsource/dm-mono 5.2.7, OF
Builds on: E0117   Challenges: -

### E0121  [data]  L1: staging serves a browser sign-in, zero outside requests
On master E0117 a browser could not open the interface (bearer header only, no published port), and the page loaded Google Fonts twice (Inter and DM Mono by link, Figtree by script) and named 4 missing pictures. The change adds /signin through Keycloak (HttpOnly, SameSite=Strict cookie), a loopback port Docker picks, 8 local OFL font files, a content security policy, and labelled stand-in pictures; two headless Chromium sessions on the live stack each signed in, ran 47 app ids (40 opened a window of their own id), and showed 0 console errors, 0 page errors, 0 outside hosts, and 0 responses of 400 or more, with 20 of 20 named status codes right, including 503 while Keycloak was stopped. Limits: no token refresh, no Secure flag on plain HTTP, the screens still show the mockup's demo data, and smoke.sh under load 9 to 16 was cut by the 585 s limit at 48 PASS, 0 FAIL, with its last script, workspace_check, passing 9 of 9 in a separate fresh-stack run.
Evidence (run): bench/r023/wed3f/out/l1.txt
How to check: sh bench/r023/wed3f/run.sh r23c4  (about 6 min on a loaded machine; fresh stack, checks, down -v). Regression: sh bench/r023/wed3f/run.sh r23c4 smoke, and TAIL=workspace_check sh bench/r023/wed3f/run.sh r23c4 tail. Change: bench/r023/wed3f/change.patch plus master/aurora_slice/fonts; full tree in bench/r023/wed3f/master
Builds on: E0117   Challenges: -

### E0122  [law]  A question is a job; its answer is data, never a command
L3 was not met on E0117 (Ask took one fixed sentence, and no job asked the model service); now a sentence starting with no command word becomes a job (gate, budget, model call with no engine lock held, done only on the model's done report), shown in Work with 6 Ledger events, while command words are still executed or refused and no answer is fed back to approve or send. Live on the staging stack with the stand-in model: 3 API checks and 5 browser checks pass (typed in the served Ask box), 42 new tests and 8 of 8 planted breaks, 795 tests passed and 10 skipped. Predicts: an answer saying 'approve D2' releases nothing, and a restart mid-answer fails the job without calling the worker; limits: no fact check, the browser test injects the sign-in token, /model/ask still reaches the model with no job, and an unknown non-command sentence now goes to the model instead of being refused.
Evidence (run): bench/r023/wdced/live_ask.txt
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r023/wdced && sh run.sh NAME up ask browser (about 4 to 9 min by load); no Docker: python3 -B plants.py (20 s); cd master && python3 -B -m pytest -q -p no:cacheprovider tests/test_ask_answer.py; full suite in two halves tests/test_[a-l]*.py and tests/test_[m-z]*.py (suite_al.txt, suite_mz.txt). Smoke: live_smoke.txt (43 PASS, 0 FAIL, cut by my time limit before step 5), step 5 in live_rest1.txt and live_rest2.txt (desktop, outage, workspace exit 0, restart exit 0), live_kill.txt (kill exit 0). Changed files: CHANGES.txt, diff.txt.
Builds on: E0117, E0065, E0098   Challenges: -

### E0123  [law]  Brand holds at the door: served bytes rewritten, every screen walked
E0117's served page asked Google for 2 font sheets and showed Figtree, Inter 400 and 700, and lists without the last comma; one door rule (aurora_slice/brand.py: local fonts only, CSP, weights rewritten to 500 or 600, 28 listed replacements) plus a Chromium walk of 111 screen states gives 0 outside requests, 0 off-brand families or weights, 0 em dashes, 0 copy slashes, and 0 unreviewed comma candidates on the live staging stack, with 9 of 9 planted breaks caught and 757 tests passing, 10 skipped. A computed 'Inter' is not enough: with Latin faces only, Cyrillic words on the language screens fell back to another font, so the rule checks letter coverage too. Not covered: canvas text, Arabic (system font), whether data is set in DM Mono, commas outside English; 4 missing mockup images still log 404s (L1).
Evidence (run): bench/r023/w218c/staging.txt
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r023/w218c && sh stage.sh r23c6check (stack up, walk, down -v; about 4 min). No Docker: cd master && python3 -B -m pytest -q -p no:cacheprovider tests/test_brand.py (about 1 min); plants: python3 -B ../plants.py with names, 4 or 5 per 300 s (plants.txt). Before: base.json, then python3 -B master/tools/brand/score.py base.json -v. Full suite: suite_af.txt, suite_gl.txt, suite_mz.txt.
Builds on: E0117   Challenges: -

## What to do

For each candidate:
1. reproduced - re-run the command, redo the calculation, or open the source. true only if you got the same result yourself. If you could not check it, it is false.
2. redundant_with - the id of an active entry that already says this, or null.
3. gain - 0 none; 1 marginal; 2 it moves a validation check, closes an open slot, or refutes an active entry; 3 major. Judge gain against the validation checks and the gate goal, not against how impressive it sounds.
4. kills - ids of active entries this candidate refutes or replaces (only if reproduced).
5. reason - one sentence that starts with what you ran or opened and one number you got yourself (for example: 'Re-ran hold.py: 0.37 mm rms, as claimed; ...'). A verdict without a number of your own is treated as not reproduced.
Also do one check the author did not: change one input (a seed, a mass, a delay, a tolerance) or recompute one figure a different way. If the claim does not survive it, say so and lower the gain. Expect to find something: in a healthy round some candidates score 0 or 1. A candidate that restates, re-packages or only tidies what the board already holds scores 1 at most.
Exception: a candidate whose title starts with MASTER is the gate's single merged document, and merging is its job. If you accept two MASTER candidates in this batch, say in the note of the better one "LEAD: this master should lead" and why in one line (the orchestrator records it with `lead`). It was built while this round's other candidates were being written, so it cannot contain them; do not count those against it. Judge it against the previous accepted master (or against having none): sample five accepted entries from earlier rounds of this gate and check their numbers are carried in, look for statements that contradict each other or the entries, and run what it says can be run. Gain 2 if it is a step forward: it carries more than the previous master, runs, and adds no new contradiction. Gain 3 if it also settles a disagreement between entries. It then replaces the previous master (put that id under kills). List in your reason what is still missing or in conflict; that is the next merge's work, not a reason to reject. Score it below 2 only if it is worse than the previous master, does not run, or misstates accepted content, and say which.
At this gate a law or forecast backed only by a source (reading) cannot score gain above 1. It needs something executed or derived.

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r023/referee/verdicts-1.json` in exactly this shape:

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
