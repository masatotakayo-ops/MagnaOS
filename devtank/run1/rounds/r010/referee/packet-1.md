# Referee packet 1 of 1 - round 10 - gate G2 CONTRACTS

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
- E0053 [law] MASTER: labels come from the workspace; previous permission holes 9/9 closed - A permission check is only as good as who supplies the label: in the E0047 master 9 of 9 probed cases are allowed (a confidential-cleared agent posts to an open group, a Plant member posts into the Finance restricted group by naming Plant, a Viewer with delegated admin approves and grants, an ended guest passes), and this master allows 0 of 9. It takes a group's label and desktop from a workspace registry, keeps area clearances separate (Personnel does not open Audit), taints an agent's writes with its own clearance, and tests every role for people and agents, with Buzz and LiveKit refusals reaching a socket mock 0 times. An empty copy gives 355 of 363 tests passed (8 drift skips, 363 of 363 with clones and mockup) and 111 of 111 planted breaks caught.
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project - In E0033's AgentVerse adapter, an Owner write_file to ' /etc/cron.d/x' or '~/.claude/settings.json' passes, is not held, and agentd's own resolve() (compiled from 9cf7afa) opens a file outside the project; a normal write also stores '{"content": ...}' instead of the content, because cloudd passes the raw body. Law: an adapter validates each argument after the component's rewriting and sends the component's wire bytes; with that fix plus a front that builds the Principal only from a verified RS256 token, a socket mock sees 0 requests for no caller, forged token and Viewer writes, and 115 tests pass (the 8 new ones that hit these defects fail on E0033), 12 of 12 planted breaks caught.
- E0041 [law] Setting law: lock, else set value, else default; locks persist - Repairs E0033's settings contract: all 92 settings now carry a default and a lock field (6 locked in a new company workspace, none for one person); 90 defaults equal the fresh mockup's effective values, and name and email are blank on purpose. The value in force is the lock, else the set value, else the default; only a workspace Owner or Admin passes a lock (never a desktop admin), a personal setting's lock moves only through lock(), and locks survive a restart. Suite: 99 passed and 4 skipped on an empty copy, 103 passed with clones and mockup, 70 of 70 planted breaks caught (settings 23 of 23); limits: get() returns AURORA's last write rather than reading the owning part, undo of a first change is still refused, and writers are fakes.
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates - Patch to E0032: all 15 missing-row plans now name the cloned candidate, its licence (cache and licence file), and the matrix decision and reason, and l3check fails the original E0032 plans (15 of 15, 40 of 55 clean); it catches 105 of 105 removed lines and 60 of 60 reversed meanings, with 13 of 13 old plants still caught. 14 of the 15 rows have 75 non-excluded search results nobody read (for example microsoft/teams-sdk for integrations), so a rejection covers one candidate, not the field. Limits: reasons are not verified against the projects, and a contradicting sentence outside the section is not caught.
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0 - A repair to E0033 (check_payload plus data/payloads.json, shapes for all 49 events) refuses all 374 missing-field, wrong-type, and unknown-field payloads in its test, where the E0033 Ledger.emit accepts 355; the suite gives 150 passed and 3 skipped, and catches 218 of 218 planted payload breaks and E0033's 53 of 53 mutants. The mockup still needs alignment: 49 of 52 literal emit sites match by key names (job.created from inbox and meeting, and setting.changed sending 'to' instead of 'value', do not), and 22 of 24 runtime demo events pass (demo record.start and record.stop send nothing). Limits: the types are this cell's reading of the mockup and contract emitters; call sites were checked for keys only, reaction.add carries no fields, and the three source-drift tests were skipped in the one-command run.
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters - For the E0038 master, identity.py now builds a Principal only from an RS256 access token checked against keys pinned by RFC 7638 thumbprint; 28 bad-token cases (wrong key, none, HS256 with the public key, expired, missing role, ended guest) make 0 adapter calls, 198 tests pass with 5 drift skips (203 with clones), and 89 of 89 planted breaks are caught (identity 24). Law: check every claim type and date at the door, because E0042's RS256 check does not refuse 11 of the 28 cleanly (one crashes) and, since adapters pass no clock to permissions.check, lets an ended guest's write_file send its PUT. Most of those 11 need a realm-signed token (a wrong mapper or token type); real Keycloak was not run, and its claim names come from documentation.
- E0049 [probe] Spec Kit analyze: 372 contradictions in E0047, fixed master gives 0 - Run as code, 12 analyze rules find 372 contradictions (226 critical) in all 55 features of E0047's specs, although l3check passes them: 0 of 55 plans name the gate or front contract, 0 task lists cover voice, and 45 plan new code before the reuse-first search is judged; E0047's tools/gen.py also crashes (KeyError 'verdict'), so its specs cannot be regenerated. The enclosed master fixes generator and specs: 0 findings, 1021 of 1021 planted removals and reversals caught (821 before the rules were anchored), 301 of 309 tests on an empty copy (8 drift skips; 309 with clones), and 92 of 92 breaks. Limits: the rules read fixed wording rather than meaning, and plants and rules have one author.
- E0050 [data] MASTER: NOCA worker reports back; approval now actually resumes it - With E0047's adapter, approving a real NOCA worker leaves it awaiting_input with 0 commands run, because noca-agent respond only records the answer and a separate resume is needed. E0047 plus follow, poll, and decide raises worker.held and a Decide item showing every call, runs the command only after a person decides, resumes, and stops at verifying (never self-passed). On an empty copy 303 of 312 tests pass (9 drift skips) and 97 of 97 breaks are caught; 312 of 312 pass with clones, mockup, and real NOCA.
- E0051 [data] MASTER: NOCA approvals become Decide items; real worker resumes - E0047's NOCA adapter could not resume a worker (NOCA's respond only records the decision; resume is a separate command); this master adds resume, answer, and NocaBridge (steps, approval requests, verdict), and with a real NOCA 0807956 CLI and store (model and target services stubbed) approve writes the file and leaves the job verifying, while deny writes nothing and fails it. On an empty HOME 305 of 314 tests pass (9 drift checks skipped, 314 of 314 with clones) and 104 of 104 planted breaks are caught (NOCA 18). Limits: only the local_file tool ran live, steps are per plan step rather than per tool call, paused and interrupted workers are not mapped, and the bridge and gate state do not survive a restart.
- E0052 [data] MASTER: role, agent, and group rules; 8 of 9 leaks closed - On the E0047 master, 8 of 9 must-refuse actions go through (ended guest writes a Buzz canvas, agent posts confidential text to an open group, Viewer named desktop admin approves a payment); the new master lets 0 through by adding a Group record, check_group at the Buzz adapter, a real clock by default, and no delegation for Viewers or Guests. An empty copy gives 339 of 347 tests passed (8 drift skips), 347 of 347 with clones, and 110 of 110 planted breaks caught. Limits: no live component ran; Buzz reads and member clearance on add_member are not enforced; content sources are declared by AURORA's caller, and only Buzz channel writes are checked.
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping - A request in words becomes a closed (key, value) list that the settings contract admits whole before writing ('turn on quiet hours at 10 pm' is recorded with source ask and undone), and a group with an agent maps to a private Buzz stream with a service-signed bot add, or a DM only for at most 9 people or one person with one agent. On an empty copy 312 of 321 tests pass (9 drift checks skipped; 321 of 321 with clones) and 103 of 103 planted breaks are caught, while the E0047 master accepts quietFrom=5000, records source settings, makes a Buzz group with no visibility tag (Buzz's default is open), and names no signer for an agent add. No Buzz relay or model was run: the grammar covers quiet hours and labelled on-off settings, each member add is held for approval, a plan is not atomic, and Ask's undo stack does not survive a restart.
- E0043 [data] MASTER: E0038 plus four repairs, 91 of 91 breaks - E0037, E0040, E0041, and E0042 are merged into one master: an empty copy gives 193 passed, 9 drift checks skipped, 19 contracts, and 91 of 91 breaks caught (202 passed with clones and run folder). Against agentd's own resolve() over 7164 paths, E0038's file adapter accepted 405 that open outside the project and this one accepts 0; unsignable event values accepted fall from 27 of 33 to 0 of 30, and reversed reuse reasons caught rise from 0 to 15 of 15. All 4 misfit mockup emit sites are fixed by spec/mockup.patch (24 of 24 running demo events accepted), with no live component run.
- E0044 [probe] Path probe: fixed adapter still writes .claude/settings.json; repair enclosed - agentd resolves relative paths against the engine's HOME (fs.rs:29), so E0042's refusal of '~/.claude/settings.json' still lets the same file through as '.claude/settings.json', unheld. Running agentd's compiled resolve() over 200 spellings, the merged E0038 adapter lets 180 through (20 outside HOME, 112 dot files), E0042's 20 (14 dot files), and the repair 6 (none of either). The repair to E0038's adapters/agentverse.py (supersedes E0042's: refuses dot names directly or through links, sends file bytes, rejects 'p\n' ids) passes 193 of 198 tests (5 drift skips), 67 of 67 breaks and 6 of 6 new ones.
- E0045 [data] Typed, read-through settings: wrong values refused 92 of 92 - A repair to the E0038 settings contract (one appended block plus 92 value types read from the running mockup) raises wrong-typed refusals from 0 to 92 of 92, makes get() answer for the 21 part-held settings from the part (never a copy, and reports a part that ignores a lock), refuses undo over an outside change, and fixes aur.gate on (constitution III; owner to confirm). On an empty copy the suite gives 174 passed and 5 drift checks skipped with 86 of 86 breaks caught (179 passed with clones); only fake parts were used.
- E0046 [data] All mockup emit sites now pass the payload check, zero exceptions - Repair to the E0038 master: the mockup was wrong for job.created (2 sites), decision.needed from toasts, and decision.done by reaction, and reaction.add now carries group, index, and kind; the contract was wrong for job.created's leftover wo and n and for setup.done written (int, not list). With tools/mockup_fix.py applied, 52 of 52 literal sites (the old pair refused 5) and 21 of 21 demo payloads (8 refused before) pass; an empty-HOME copy gives 172 passed, 7 drift checks skipped, 71 of 71 breaks, and 31 of 31 events from the real page are accepted. Limits: site payload values are hand-written; the evo, oven, and git push decision toasts were not driven, the git push one has no matching decision.done, and non-decision action toasts now sound like ordinary toasts.

## Open slots
- The current contracts master records a setting change without saying where it came from (the settings app, a request in words, a policy, or an undo). History tuples hold key, place, old, and new only. Add a source to every recorded change and to setting.changed, carry in the request-in-words path that turns 'turn on quiet hours at 10 pm' into an admitted change list, and write a test that fails when the source is dropped or wrong.
- In the current master the safety gate lets a person approve an action without checking that person's clearance for the data the action touches, and adding a member to a group never checks the joiner's clearance. Close both: an approver below the action's label is refused, and a member add into a restricted or confidential group is refused unless the joiner is cleared, with tests for people and agents that reach a socket mock zero times.
- The NOCA adapter in the current master cannot resume a worker after a person approves, because NOCA's respond only records the answer. Merge a working approve, deny, and resume path into the master so a held worker becomes a Decide item, runs nothing until decided, resumes, and stops at verifying, and so paused or interrupted workers map to job states. Show tests that fail on the old adapter.
- Several missing-row plans reject or leave open a partial-fit candidate while other permissive search results were never read (for example six for the Teams, Zoom, and Webex connectors, five for calendar). For the rows with unread results, read the best two candidates in the clones, record licence and what each delivers with file and line evidence, and turn every 'adopting that part is still open' into a decision with a reason.

## Canon from earlier gates (settled; full text in gates/)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (G1)
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (G1)
- E0020 [data] MASTER: licences by path:line; NOCA service archives block sale  (G1)
- E0021 [data] Settings split: 8 of 92 held by adopted parts today  (G1)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0024 [law] Device Bridge law: desktop agents need an AURORA service on-device  (G1)
- E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail  (G1)
- E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable  (G1)
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour  (G1)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL  (G1)
- E0030 [data] MASTER: 10-30-15 with tool lists, settings split, NOCA archives  (G1)
- E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended  (G1)
- E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents  (G1)
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects  (G1)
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

### E0055  [forecast]  Trial merge passes 4 of 9 acceptance tests; two repairs give 7
A trial merge of E0053, E0050, E0049, and E0054 keeps every test function but fails 1 test, because no Buzz group made from a plan gets a workspace record, and neither NOCA master holds a job when the worker is paused. apply.py fixes both (383 of 393 tests on an empty HOME, 10 drift skips, 144 of 144 breaks; 393 of 393 with clones; real NOCA pause then approve runs 1 command and stops at verifying) and moves the acceptance score from 4 to 7 of 9. Forecast for the gate: still failing are an uncleared Admin approving a confidential post, and operability, where Ask accepts 0 of 57 adapter phrases.
Evidence (run): bench/r010/we039/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r010/we039/run.sh (about 5 minutes; rebuilds the merge and repair, runs acceptance_test.py, test.sh, and live_pause.py)
Builds on: E0053, E0050, E0049, E0054   Challenges: -

### E0056  [data]  MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171
E0053 plus E0049, E0054, E0051, E0044, and E0048 is one package: an empty copy gives 440 of 450 tests passed (10 drift skips) and 171 of 171 planted breaks caught, 450 of 450 with clones and real NOCA, and Spec Kit analyze finds 0 contradictions in 55 features. New here: an uncleared joiner or approver is refused (a socket mock sees 0 requests), a new Buzz group records its label once, and paused or interrupted NOCA workers hold the job; 15 of the merged tests fail on E0053's package. Limits: no live Buzz, LiveKit, Keycloak, or cloudd, NOCA uses a stub model, state is lost on restart, a group created with no label is recorded open, and the unread reuse candidates are not decided.
Evidence (run): bench/r010/w4b5e/model.py
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r010/w4b5e && python3 model.py (about 5 min; saved in model.out and empty.out); python3 model.py --drift (2 min, drift.out); python3 model.py --old (old.out); python3 model.py --rebuild (step counts, build.out)
Builds on: E0053, E0049, E0054, E0051, E0044, E0048   Challenges: E0053

### E0057  [data]  Policy locks and undos now name their source; E0054 mislabels both
E0054 records an owner's policy lock and a settings-app undo as src 'settings' (and an Ask undo as 'ask'), though the mockup sends 'admin' and 'undo'. A small repair to E0054 stamps both inside lock() and undo() so no caller of set() can claim them: on an empty HOME 319 of 328 tests pass (9 drift skips) and 108 of 108 breaks are caught; on the E0053 plus E0054 merge, with one test line added, 385 of 385 pass with clones, and 376 of 385 (9 skips) with 131 of 131 breaks on an empty HOME.
Evidence (run): bench/r010/wfa64/run.out
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r010/wfa64 && sh run.sh (new test fails on unpatched E0054, then the patched E0054 suite, then the merge) and sh run4.sh (merge plus the one test line). Run them separately; each took under 10 minutes on the loaded machine. Apply with python3 apply.py <master>; files listed in CHANGES.txt.
Builds on: E0054, E0053   Challenges: -

### E0058  [data]  Open adoptions decided: 35 candidates judged, 0 left open
One replaced block in E0049's tools/reuse_decision.py turns all 7 'still open' rows into decisions and judges 28 unread candidates (two in each of 14 rows; unread falls from 75 to 47): adopt etherpad, tsdav, mail-use, Vexa (bots only), and reg-cli as a test tool in place of jest-image-snapshot; reject the other 30. An empty HOME copy gives 305 of 313 tests passed (8 drift skips; 313 of 313 with clones), 92 of 92 breaks, 1021 of 1021 plants, and 0 analyze findings; 3 of the 4 new tests fail on the unchanged base. Limits: no candidate was run, verdicts are this cell's reading of one cited line or passage each, 6 large repositories were read as licence and README only, and dependency licences of the adopted five were not scanned.
Evidence (run): bench/r010/w5c05/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r010/w5c05/run.sh (no network, about 2 minutes). Cited files: bench/r010/w5c05/change/spec/reuse_ev; verdicts and commits: change/spec/decisions.json; apply list: CHANGES.txt
Builds on: E0049, E0037   Challenges: -

### E0059  [law]  Clear approvers and joiners: 10 of 10 leaks close to 0
Law: whoever approves an action or joins a group must be cleared for every label it touches (sources, agent taint, place), and an approval is bound to those labels. On the E0053 master 10 of 10 probed cases reach a socket relay (6 uncleared people or agents added to confidential, restricted, or Personnel groups, and 4 posts released by approvers below the label); with this repair 0 of 10 do. The repaired master passes 389 of 397 tests (8 drift skips, not run with clones) and catches 119 of 119 planted breaks; no live Buzz was run, and NOCA's gate.hold() still passes no labels.
Evidence (run): bench/r010/wfaac/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r010/wfaac/run.sh (about 1 minute; add the argument full for the planted breaks, about 8 minutes; earlier full output in bench/r010/wfaac/check.out)
Builds on: E0053   Challenges: -

### E0060  [law]  Approvers and joiners need the data's clearance; approvals bind labels
Release and membership are effects on data, so both need the data's clearance: the E0053 master allows 7 of 7 must-refuse cases (uncleared approver, uncleared person or agent joining a classified group) and this change to its permission, gate, job, and Buzz adapter contracts allows 0 of 7, with a cleared joiner still admitted. The gate keeps every label check() saw (agent taint and place included), asks the approver for each, and voids the approval if the labels change; with clones 404 tests pass, and all 121 planted breaks are caught (by full run plus a re-run of the five touched contracts after one added case).
Evidence (run): bench/r010/wf871/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r010/wf871/run.sh (probe on E0053 and patched copy, suite on an empty HOME, drift; about 12 minutes on the shared machine; run.out predates one added test room, see breaks.out and drift_final.out). Apply list: bench/r010/wf871/CHANGES.txt. No live Buzz, LiveKit, or Keycloak was run; the relay is a socket mock. Not covered: Keycloak add_to_group carries no label, job.hold without data passes, and clearance labels are declared by AURORA's caller.
Builds on: E0053   Challenges: -

## What to do

For each candidate:
1. reproduced - re-run the command, redo the calculation, or open the source. true only if you got the same result yourself. If you could not check it, it is false.
2. redundant_with - the id of an active entry that already says this, or null.
3. gain - 0 none; 1 marginal; 2 it moves a validation check, closes an open slot, or refutes an active entry; 3 major. Judge gain against the validation checks and the gate goal, not against how impressive it sounds.
4. kills - ids of active entries this candidate refutes or replaces (only if reproduced).
5. reason - one sentence that starts with what you ran or opened and one number you got yourself (for example: 'Re-ran hold.py: 0.37 mm rms, as claimed; ...'). A verdict without a number of your own is treated as not reproduced.
Also do one check the author did not: change one input (a seed, a mass, a delay, a tolerance) or recompute one figure a different way. If the claim does not survive it, say so and lower the gain. Expect to find something: in a healthy round some candidates score 0 or 1. A candidate that restates, re-packages or only tidies what the board already holds scores 1 at most.
Exception: a candidate whose title starts with MASTER is the gate's single merged document, and merging is its job. If you accept two MASTER candidates in this batch, say in the note of the better one "LEAD: this master should lead" and why in one line (the orchestrator records it with `lead`). It was built while this round's other candidates were being written, so it cannot contain them; do not count those against it. Judge it against the previous accepted master (or against having none): sample five accepted entries from earlier rounds of this gate and check their numbers are carried in, look for statements that contradict each other or the entries, and run what it says can be run. Gain 2 if it is a step forward: it carries more than the previous master, runs, and adds no new contradiction. Gain 3 if it also settles a disagreement between entries. It then replaces the previous master (put that id under kills). List in your reason what is still missing or in conflict; that is the next merge's work, not a reason to reject. Score it below 2 only if it is worse than the previous master, does not run, or misstates accepted content, and say which.

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r010/referee/verdicts-1.json` in exactly this shape:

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
