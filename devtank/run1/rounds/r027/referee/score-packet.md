# Scorer packet - round 27 - gate G5 BUILD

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

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: Every screen in the screen inventory that claims a live API shows data that came from that API on the running stack: changing the data through the API changes the screen, and stopping the service turns the screen to a clear unavailable state, not stale or invented data.
- V2: The first-run setup wizard, driven in a browser from an empty stack, creates the workspace, the first Admin, at least two desktops, and the model setting, and a second person can then sign in through Keycloak and see only their desktops.
- V3: Settings is one place: a workspace setting changed in Settings (for example air-gapped mode or the model) takes effect on every desktop, is recorded once in the workspace chain, and survives a full stack restart.
- V4: Decide on the live stack: a held effect appears in Decide for the right person, approve and deny each change what happens downstream, and a person without the role sees no approve control and is refused by the API if they call it directly.
- V5: People, Groups, and Agents read from and write to Buzz on the live stack: a new group made in the interface exists as a private stream in Buzz, and a message posted by an agent appears in the group screen with its verified signature.
- V6: Meetings on the live stack: starting a meeting from the interface gives a working LiveKit room, an agent can join it, and the join shows in the meeting screen and in that desktop's Ledger.
- V7: The Admin center lists users, desktops, roles, and budgets from Keycloak and the services on the live stack, and an Admin change made there (a role, or a budget) is enforced by the API at once.
- V8: The interface switches language between English and Arabic on every served screen, with right-to-left layout in Arabic, no untranslated strings on core screens, and no layout overflow at 1280 by 800 and at phone width.

## Active entries (18). Full text and evidence: board/entries/<id>.md

- E0122 [law] A question is a job; its answer is data, never a command - L3 was not met on E0117 (Ask took one fixed sentence, and no job asked the model service); now a sentence starting with no command word becomes a job (gate, budget, model call with no engine lock held, done only on the model's done report), shown in Work with 6 Ledger events, while command words are still executed or refused and no answer is fed back to approve or send. Live on the staging stack with the stand-in model: 3 API checks and 5 browser checks pass (typed in the served Ask box), 42 new tests and 8 of 8 planted breaks, 795 tests passed and 10 skipped. Predicts: an answer saying 'approve D2' releases nothing, and a restart mid-answer fails the job without calling the worker; limits: no fact check, the browser test injects the sign-in token, /model/ask still reaches the model with no job, and an unknown non-command sentence now goes to the model instead of being refused.
- E0119 [probe] Screen inventory: 88 of 94 screens are mockup data on E0117 - On E0117's live staging stack, 94 enumerated screens against the 55 features give 5 that show server data after an action, 1 input path (command bar to /say) and 88 stand-ins (15 with an existing route they never use); the page calls no API on load, so after a reload 0 screens show a waiting decision. Drift: 61 s and 133 s after Ask (two runs, mock-realm server) the page says job J1 is done while the server still holds it queued with D1 open. The base fails the check with 149 problems (no inventory); with it, 0 problems and 7 of 7 planted breaks caught.
- E0120 [data] L1: staging stack serves the interface; browser loads it clean - On E0117 the page needed a Bearer header no browser sends and linked Google Fonts; this change adds a Keycloak sign-in page with HttpOnly cookie and renewal, serves Inter 500 and 600 and DM Mono itself, and sets a same-origin content security policy. Headless Chromium on the live stack passes 17 of 17 (47 app windows, 12 themes, no console errors or warnings, 0 outside requests), 10 of 10 unit plants and 8 of 8 live plants go red, tests give 760 passed, 10 skipped, and smoke gives 60 passed, 0 failed in two runs (51, then the 9 workspace checks cut off by my time limit). Limits: 5 artwork files the mockup asks for are not in the spec bundle and are dashed boxes or blank stand-ins; no host port is published, so the check reaches the stack through a loopback forwarder to the container address (works on Linux, not on the Mac); screens still show mockup demo data; restart check, kill check, meeting join, and Mac not run.
- E0123 [law] Brand holds at the door: served bytes rewritten, every screen walked - E0117's served page asked Google for 2 font sheets and showed Figtree, Inter 400 and 700, and lists without the last comma; one door rule (aurora_slice/brand.py: local fonts only, CSP, weights rewritten to 500 or 600, 28 listed replacements) plus a Chromium walk of 111 screen states gives 0 outside requests, 0 off-brand families or weights, 0 em dashes, 0 copy slashes, and 0 unreviewed comma candidates on the live staging stack, with 9 of 9 planted breaks caught and 757 tests passing, 10 skipped. A computed 'Inter' is not enough: with Latin faces only, Cyrillic words on the language screens fell back to another font, so the rule checks letter coverage too. Not covered: canvas text, Arabic (system font), whether data is set in DM Mono, commas outside English; 4 missing mockup images still log 404s (L1).
- E0141 [law] Role change law: the door refuses older tokens that disagree - A bearer token is a cached copy of a right, so the one door must refuse a token whose role differs from the last role AURORA set and that was issued no later than that change plus 30 s; role changes are Owner or Admin only, held by the gate on the workspace (never on a personal desktop). In the served Admin center window on a wizard-built live stack, demoting an Admin makes her still unexpired Admin token get 401 on 7 of 7 doors, also after a slice restart, while with that one check removed the same test gets 200 on 6 of 7 (the seventh is 409 for a bad request); a budget lowered to 0 there refuses 3 of 3 next jobs with 0 model calls. Predicts: any door that trusts only the token keeps a demoted person's rights until it expires (about 300 s here); a redraw that resets the role picker asked for Member when Viewer was picked (planted, red).
- E0131 [data] People, Groups, Agents on Buzz and LiveKit Meetings, live - On E0124, a group made in the interface is a private Buzz stream after a Decide yes, an agent's post waits in Decide and then shows with a checked BIP-340 signature, and a meeting started on screen shows an agent's real media join with its Ledger entry: browser walk 29 PASS, 0 failed (E0124 unchanged fails at the first Groups check). Screens check 19 PASS, smoke 63 of 63 (in 3 pieces), 8 of 8 deleted guards turn a unit test red, and the suite gives 816 passed, 10 skipped after regenerating the designs. Limits: stand-in model, the agent's media client is a headless Chromium runner, no human audio or video, private streams only (the mockup's threads, reactions, DMs, and forums are gone from these windows), Mac not run.
- E0129 [law] Offer a setting only if read where it acts, at use - Settings law: a row is changeable only if code reads it from the one workspace holder at the moment it acts (4 keys: air-gapped, model, worker answering, own budget warning), the other 90 are counted as not connected and refused, and setting a value already in force writes nothing. Live on E0117 plus this change, 3 changes made on the served Settings screen show 9 of 9 desktop effects (3 settings by plant, finance, personal) without a restart and 9 of 9 after full down and up, with 3 setting.changed entries in the workspace chain and 0 in the 3 desktop chains; reading the model once at start gives 6 of 9. Limits: stand-in model, air-gap effect read from each engine's status (no outside call attempted), the older /say path can still record unconnected keys, smoke.sh not rerun, base has no sign-in or local fonts (test injects the token, 4 Google font requests aborted), and the full run was cut by its 590 s timeout after the last check (teardown run by hand).
- E0137 [probe] Backing probe: Inbox, Calendar, Files were mockup data; now served - A three-row probe (does the window ask its GET, show no mockup sample, empty when the GET is blocked, recover) gives 12 of 12 FAIL on unchanged E0130 and 12 of 12 PASS on this one change to it. On the live stack the windows then show Decide holds, a real Buzz message (same event id on the relay), bookings with a signed Ledger entry, and files through the real AgentVerse adapter (link to the Ledger key refused, 409), and keep no row when the slice is stopped: 31 checks 0 failed, 13 of 13 guard deletions red, 848 tests passed and 10 skipped, base screens check 0 failed. Limits: mail, chat, and work calendars are drop-file stand-ins, project homes are folders (no AgentVerse), sorting is a fixed rule, no reply or outward sync, sidebar counts and desktop widgets still show sample numbers, Mac not run; not a MASTER.
- E0138 [data] Service down: Work, Decide, Ledger show unavailable, no stale cards - E0130's served bridge keeps old cards (33 to 46 counted) and the Decide badge when the slice stops; with a change to bridge.js and web.py, all three live windows show a labelled unavailable notice after 1 lost read (8.3 to 10.0 s for a killed or paused slice, under 2 s for an injected 503), with 0 cards, old or sample text, and no 'Nothing waits' or 'All quiet' claim, and recover with no reload 1.5 to 4.5 s after the start command. Live seeded stack: 66 PASS, 0 failed, 6 planted breaks each red on its named rule; the base screens check stays 0 failed. Limits: a request already in flight when the service goes silent gets no notice, the other screens and widgets (Settings, Line yield sample) are untouched, 503 is injected in the browser, stand-in model and worker, Mac not run.
- E0135 [law] Translate only AURORA's words; offer approve only to who may - Display law on E0124: the server and Ledger stay English, one in-page translator changes only AURORA's words from a closed list (user words are marked and left), and an approve control is drawn only if the board says this person may approve (on E0124 a Member who did not ask saw 1 Approve button, refused 409 on use). Live staging stack at 1280 by 800 and 390 by 844: 106 checks pass, 0 fail, for sign-in, gate, bar, Ask window, Work, Decide, and Ledger (no untranslated string, no overflow, Arabic in a served DejaVu Sans face, Member and Viewer see no approve control), the old screens check is 19 of 19, and 5 of 5 planted breaks turn only their own column red. Limits: the switch turns all 47 app windows right to left but only 5 are fully Arabic (3421 English strings left); toasts not scanned; Arabic wording not reviewed by a native speaker; stand-in model; Mac not run; and the floating chat bar, unchanged, sends nothing to the server (mockup sample replies).
- E0127 [data] Live Settings screen: one change, every desktop, survives down and up - On a copy of E0117, a served Settings window backed by GET and POST /settings changed air-gapped mode and the answering model: 4 of 4 opened desktops took both without a restart, the workspace chain holds each change once (0 in 4 desktop chains), and both held after a full stack down and up (planted per-desktop holder goes red; codes 401, 409, 200, 503). E0117 also lost an admin's lock at restart (restored under the wrong key) and brought a removed company lock back; both fixed, 759 tests pass and 10 are skipped. Found and not fixed: while air-gapped, an approved send on the live stack is refused (409, 'buzz is outside this server') and the job stays held, because only loopback counts as this server.
- E0128 [law] MASTER: G5 merge; a card shows only the server's state - E0117 plus E0119, E0120, E0122, and E0123 in one tree (brand.py fonts and copy, web.py sign-in and stricter CSP), plus one law: a job card's status is copied from /state, outside the demo timers, and loaded on page open, so a queued job held in Decide shows Waiting, not Done. On the live stack: L1 17 of 17, Ask 3 API and 5 browser checks, brand walk 111 screens with 0 findings, 20 of 20 gate, refusal, up, live, and meeting checks; 805 tests passed, 10 skipped; 4 of 4 planted breaks red. Predicts no server card ever differs from /state for more than one 4 s read; sample cards remain on Work, Decide, and Ledger.
- E0142 [data] MASTER: outage notices, Admin center, Inbox, Calendar, Files folded - E0136 plus E0138, E0141, and E0137: one wizard-built stack passes 389 live checks, 0 failed (wizard 36, restart 28, Ask to Meetings 49, English and Arabic 146, Inbox, Calendar, Files 40, Admin 28, outage 62); 879 tests pass, 10 skipped; smoke.sh 63 of 63 on a seeded stack; 26 of 26 planted breaks red. The fold exposed a fault neither entry showed alone: wizard names against Keycloak numbers meant a demoted wizard-made person kept the old rights and no role approval could find its asker; fixed, a demoted Admin's old token now gets 401 on 16 of 16 doors, the new windows included. Limits: stand-in model, worker, agent media, and mail, chat, and calendar connectors; stages ran as 7 commands on one stack; new windows are not translated; Mac not run.
- E0145 [data] Admin center live on E0136; folding E0141 as written breaks it - E0141 keys people by Keycloak subject but E0136 renames them to user names: folded as written, every role approval fails (409 'no such person'), and with only the door order wrong a demoted Admin's old token still answers 200. With the door before the rename, the live stack refuses it on 18 of 18 doors (also after restart), a 0 budget refuses 3 of 3 jobs with 0 model calls, role and budget changes read back from verified Ledgers, and a stopped Keycloak gives 503 with 0 rows and recovers. Also fixed: a demoted Viewer on E0136 still got 200 from /meeting/token (the agent's room key) and /model/ask, now 409.
- E0146 [law] Air-gap law: guard every connection where it is made, read then - A guard around engine operations misses every client called outside them: on unchanged E0136, air-gapped, a listener outside the compose network took 4 new connections (2 Asks, /model/ask, model list) with 0 Ledger entries, and an approved Buzz group was refused. One rule on every socket connect and name lookup in every thread (only this machine and the named stack services, setting read at that moment), repeated in the forwarding model service which fails closed, gives 22 of 22 live checks: 0 connections while on, 6 of 6 refusals in the workspace chain, Buzz and LiveKit still served, and the listener reached again when off without a restart. 8 of 8 planted breaks turn the 6 new tests red and 861 tests pass, 10 skipped (two runs: 847 and 14). Predicts a new Python client in these two processes is covered with no code; it breaks for third-party containers (Keycloak, Buzz, LiveKit, Postgres, Redis), child processes, and already open connections, which need a firewall; stand-in model, API driven (no browser), smoke.sh and Mac not run.
- E0147 [law] Paint law: only what AURORA drew from a server read shows - A content surface paints only nodes marked data-live from a closed list (plus the real Ask input boxes), by one CSS rule; everything else says Not connected, so nothing invented can show, without a list of screens. On a fresh wizard-built live stack a walk of 47 apps and the panels passes 12 of 12 (0 mockup sample hits in 355 painted strings; home widgets, Work, Ask, and Settings follow service changes; blocked reads leave no number or row), while E0136 fails 8 of 11 with 282 hits on 35 surfaces on the no-Docker harness; E0136's 259 live checks still pass, 858 tests pass with 10 skipped, and 5 of 5 planted breaks go red. Predicts: a new mockup screen with no renderer says Not connected; breaks if a renderer copies mockup data into a data-live node, or in the chrome (top bar, dock, side list, desktop menu, wizard), which the rule does not cover.
- E0125 [data] MASTER: served sign-in, Ask jobs, live Work, Decide, and Ledger - E0117 plus E0120, E0122, E0123, and E0119's inventory now shows only server data on Work, Decide, and Ledger; the mockup's demo timers cannot mark a job done (65 s after asking, server queued and page 'Waiting on you'), and the brand walk's two false list hits are fixed. On a fresh staging stack the browser check gives 15 of 15 and smoke 63 passed, 0 failed; tests give 811 passed, 10 skipped, and 6 of 6 planted breaks turn a screen test red. Limits: stand-in model and worker, Mac not run, no desktop switcher (?desktop=), budget change from the Ledger screen not exercised live, the List and Board toggle and new-work-order, pause, and resume controls do nothing or are gone, and the other screens are still mockup data.
- E0126 [data] Wizard sets up an empty stack: accounts, desktops, model - On a live stack with 0 Keycloak users, Chromium drives the served wizard to create a workspace, 1 Owner and 2 Members, 3 desktops, and the model choice; each then signs in and the desktop switcher and /desktops show only their own, the model service is asked for the chosen model, and a second setup is refused, also after a slice restart. 12 of 12 unit plants and 4 of 4 live plants go red; 780 tests passed, 10 skipped; E0120's 17 browser checks still pass on the seeded realm. Limits: needs E0120 underneath; widgets and app windows still show mockup demo data (other wizard steps are not saved); no full down and up, smoke.sh, or Mac run; Ask 'finish setup' inside the wizard closes it without creating anything.

This gate ends in one build branch. Entries whose title starts with MASTER are attempts at it; the newest accepted one is the swarm's current answer. Score a check 1 only when that single document meets it with numbers carried in, 0.5 when the board meets it but only across separate entries or entries that disagree with each other, 0 otherwise. If there is no master yet, no check scores above 0.5. Score each check on its content even when no master exists yet (0 if the board does not address it, 0.5 if it does). Do not spend an open question on asking for a master document: the script already gives that job to one cell each round. Each open question names one piece of missing or contradictory content, so that four cells can work on four different gaps.

Canon from earlier gates is in gates/*-canon.md and counts as known.

## What to do

1. Score the swarm's current answer (the active entries, plus canon) against every validation check: 1 met with evidence you checked, 0.5 partly, 0 not met. Open the entry files and re-run evidence where a score depends on it.
2. Write up to 4 open questions that tell the cells where the answer is weakest. Make them different from each other, since each goes to different cells. Use your own words and do not reveal the checks. Keep each one under 600 characters and complete in itself: a cell sees only its own question.

Write JSON to `/home/user/MagnaOS/devtank/run1/rounds/r027/referee/score.json` in exactly this shape:

```json
{
 "validation": {
  "V1": 0.5,
  "V2": 0.5,
  "V3": 0.5,
  "V4": 0.5,
  "V5": 0.5,
  "V6": 0.5,
  "V7": 0.5,
  "V8": 0.5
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


## Orchestrator note

The leading master is E0142. Score against E0142.
