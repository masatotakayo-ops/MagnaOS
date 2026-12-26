# Scorer packet - round 10 - gate G2 CONTRACTS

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

## Gate goal

Write the contracts as code with tests: the job model, the event contract, the settings schema, the permission model and one adapter interface per adopted component. A contract without a test that can fail does not count.

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: The event contract lists every event in the architecture document's interface table plus meeting, message, setting, and setup events, each with a typed payload and a test that rejects a malformed payload  How: run the contract tests and compare with the architecture table
- V2: The job model encodes the seven lifecycle states from the architecture document and rejects an illegal transition (for example Asked to Done) in a test  How: run the job tests
- V3: The permission model encodes Owner, Admin, Member, Viewer, and Guest, delegated admins per desktop, and clearances, and a test shows a Viewer cannot change a workspace setting while an Owner can  How: run the permission tests
- V4: The settings schema carries key, scope (device, me, desktop, workspace), source, default, and lock, and a test shows a locked setting refuses a user change and accepts an admin change  How: run the settings tests
- V5: The adapter interface for AgentVerse sits behind a deny-by-default front gate and a test shows an unauthenticated call to a cloudd route is refused  How: run the adapter tests against a mock cloudd
- V6: For three features chosen from the gap matrix's missing rows, the spec names the reuse-first candidate considered and why it was adopted or not  How: read the specs and the cache in bench/reuse

## Active entries (17). Full text and evidence: board/entries/<id>.md

- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project - In E0033's AgentVerse adapter, an Owner write_file to ' /etc/cron.d/x' or '~/.claude/settings.json' passes, is not held, and agentd's own resolve() (compiled from 9cf7afa) opens a file outside the project; a normal write also stores '{"content": ...}' instead of the content, because cloudd passes the raw body. Law: an adapter validates each argument after the component's rewriting and sends the component's wire bytes; with that fix plus a front that builds the Principal only from a verified RS256 token, a socket mock sees 0 requests for no caller, forged token and Viewer writes, and 115 tests pass (the 8 new ones that hit these defects fail on E0033), 12 of 12 planted breaks caught.
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates - Patch to E0032: all 15 missing-row plans now name the cloned candidate, its licence (cache and licence file), and the matrix decision and reason, and l3check fails the original E0032 plans (15 of 15, 40 of 55 clean); it catches 105 of 105 removed lines and 60 of 60 reversed meanings, with 13 of 13 old plants still caught. 14 of the 15 rows have 75 non-excluded search results nobody read (for example microsoft/teams-sdk for integrations), so a rejection covers one candidate, not the field. Limits: reasons are not verified against the projects, and a contradicting sentence outside the section is not caught.
- E0041 [law] Setting law: lock, else set value, else default; locks persist - Repairs E0033's settings contract: all 92 settings now carry a default and a lock field (6 locked in a new company workspace, none for one person); 90 defaults equal the fresh mockup's effective values, and name and email are blank on purpose. The value in force is the lock, else the set value, else the default; only a workspace Owner or Admin passes a lock (never a desktop admin), a personal setting's lock moves only through lock(), and locks survive a restart. Suite: 99 passed and 4 skipped on an empty copy, 103 passed with clones and mockup, 70 of 70 planted breaks caught (settings 23 of 23); limits: get() returns AURORA's last write rather than reading the owning part, undo of a first change is still refused, and writers are fakes.
- E0049 [probe] Spec Kit analyze: 372 contradictions in E0047, fixed master gives 0 - Run as code, 12 analyze rules find 372 contradictions (226 critical) in all 55 features of E0047's specs, although l3check passes them: 0 of 55 plans name the gate or front contract, 0 task lists cover voice, and 45 plan new code before the reuse-first search is judged; E0047's tools/gen.py also crashes (KeyError 'verdict'), so its specs cannot be regenerated. The enclosed master fixes generator and specs: 0 findings, 1021 of 1021 planted removals and reversals caught (821 before the rules were anchored), 301 of 309 tests on an empty copy (8 drift skips; 309 with clones), and 92 of 92 breaks. Limits: the rules read fixed wording rather than meaning, and plants and rules have one author.
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping - A request in words becomes a closed (key, value) list that the settings contract admits whole before writing ('turn on quiet hours at 10 pm' is recorded with source ask and undone), and a group with an agent maps to a private Buzz stream with a service-signed bot add, or a DM only for at most 9 people or one person with one agent. On an empty copy 312 of 321 tests pass (9 drift checks skipped; 321 of 321 with clones) and 103 of 103 planted breaks are caught, while the E0047 master accepts quietFrom=5000, records source settings, makes a Buzz group with no visibility tag (Buzz's default is open), and names no signer for an agent add. No Buzz relay or model was run: the grammar covers quiet hours and labelled on-off settings, each member add is held for approval, a plan is not atomic, and Ask's undo stack does not survive a restart.
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters - For the E0038 master, identity.py now builds a Principal only from an RS256 access token checked against keys pinned by RFC 7638 thumbprint; 28 bad-token cases (wrong key, none, HS256 with the public key, expired, missing role, ended guest) make 0 adapter calls, 198 tests pass with 5 drift skips (203 with clones), and 89 of 89 planted breaks are caught (identity 24). Law: check every claim type and date at the door, because E0042's RS256 check does not refuse 11 of the 28 cleanly (one crashes) and, since adapters pass no clock to permissions.check, lets an ended guest's write_file send its PUT. Most of those 11 need a realm-signed token (a wrong mapper or token type); real Keycloak was not run, and its claim names come from documentation.
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0 - A repair to E0033 (check_payload plus data/payloads.json, shapes for all 49 events) refuses all 374 missing-field, wrong-type, and unknown-field payloads in its test, where the E0033 Ledger.emit accepts 355; the suite gives 150 passed and 3 skipped, and catches 218 of 218 planted payload breaks and E0033's 53 of 53 mutants. The mockup still needs alignment: 49 of 52 literal emit sites match by key names (job.created from inbox and meeting, and setting.changed sending 'to' instead of 'value', do not), and 22 of 24 runtime demo events pass (demo record.start and record.stop send nothing). Limits: the types are this cell's reading of the mockup and contract emitters; call sites were checked for keys only, reaction.add carries no fields, and the three source-drift tests were skipped in the one-command run.
- E0044 [probe] Path probe: fixed adapter still writes .claude/settings.json; repair enclosed - agentd resolves relative paths against the engine's HOME (fs.rs:29), so E0042's refusal of '~/.claude/settings.json' still lets the same file through as '.claude/settings.json', unheld. Running agentd's compiled resolve() over 200 spellings, the merged E0038 adapter lets 180 through (20 outside HOME, 112 dot files), E0042's 20 (14 dot files), and the repair 6 (none of either). The repair to E0038's adapters/agentverse.py (supersedes E0042's: refuses dot names directly or through links, sends file bytes, rejects 'p\n' ids) passes 193 of 198 tests (5 drift skips), 67 of 67 breaks and 6 of 6 new ones.
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171 - E0053 plus E0049, E0054, E0051, E0044, and E0048 is one package: an empty copy gives 440 of 450 tests passed (10 drift skips) and 171 of 171 planted breaks caught, 450 of 450 with clones and real NOCA, and Spec Kit analyze finds 0 contradictions in 55 features. New here: an uncleared joiner or approver is refused (a socket mock sees 0 requests), a new Buzz group records its label once, and paused or interrupted NOCA workers hold the job; 15 of the merged tests fail on E0053's package. Limits: no live Buzz, LiveKit, Keycloak, or cloudd, NOCA uses a stub model, state is lost on restart, a group created with no label is recorded open, and the unread reuse candidates are not decided.
- E0057 [data] Policy locks and undos now name their source; E0054 mislabels both - E0054 records an owner's policy lock and a settings-app undo as src 'settings' (and an Ask undo as 'ask'), though the mockup sends 'admin' and 'undo'. A small repair to E0054 stamps both inside lock() and undo() so no caller of set() can claim them: on an empty HOME 319 of 328 tests pass (9 drift skips) and 108 of 108 breaks are caught; on the E0053 plus E0054 merge, with one test line added, 385 of 385 pass with clones, and 376 of 385 (9 skips) with 131 of 131 breaks on an empty HOME.
- E0058 [data] Open adoptions decided: 35 candidates judged, 0 left open - One replaced block in E0049's tools/reuse_decision.py turns all 7 'still open' rows into decisions and judges 28 unread candidates (two in each of 14 rows; unread falls from 75 to 47): adopt etherpad, tsdav, mail-use, Vexa (bots only), and reg-cli as a test tool in place of jest-image-snapshot; reject the other 30. An empty HOME copy gives 305 of 313 tests passed (8 drift skips; 313 of 313 with clones), 92 of 92 breaks, 1021 of 1021 plants, and 0 analyze findings; 3 of the 4 new tests fail on the unchanged base. Limits: no candidate was run, verdicts are this cell's reading of one cited line or passage each, 6 large repositories were read as licence and README only, and dependency licences of the adopted five were not scanned.
- E0059 [law] Clear approvers and joiners: 10 of 10 leaks close to 0 - Law: whoever approves an action or joins a group must be cleared for every label it touches (sources, agent taint, place), and an approval is bound to those labels. On the E0053 master 10 of 10 probed cases reach a socket relay (6 uncleared people or agents added to confidential, restricted, or Personnel groups, and 4 posts released by approvers below the label); with this repair 0 of 10 do. The repaired master passes 389 of 397 tests (8 drift skips, not run with clones) and catches 119 of 119 planted breaks; no live Buzz was run, and NOCA's gate.hold() still passes no labels.
- E0050 [data] MASTER: NOCA worker reports back; approval now actually resumes it - With E0047's adapter, approving a real NOCA worker leaves it awaiting_input with 0 commands run, because noca-agent respond only records the answer and a separate resume is needed. E0047 plus follow, poll, and decide raises worker.held and a Decide item showing every call, runs the command only after a person decides, resumes, and stops at verifying (never self-passed). On an empty copy 303 of 312 tests pass (9 drift skips) and 97 of 97 breaks are caught; 312 of 312 pass with clones, mockup, and real NOCA.
- E0052 [data] MASTER: role, agent, and group rules; 8 of 9 leaks closed - On the E0047 master, 8 of 9 must-refuse actions go through (ended guest writes a Buzz canvas, agent posts confidential text to an open group, Viewer named desktop admin approves a payment); the new master lets 0 through by adding a Group record, check_group at the Buzz adapter, a real clock by default, and no delegation for Viewers or Guests. An empty copy gives 339 of 347 tests passed (8 drift skips), 347 of 347 with clones, and 110 of 110 planted breaks caught. Limits: no live component ran; Buzz reads and member clearance on add_member are not enforced; content sources are declared by AURORA's caller, and only Buzz channel writes are checked.
- E0043 [data] MASTER: E0038 plus four repairs, 91 of 91 breaks - E0037, E0040, E0041, and E0042 are merged into one master: an empty copy gives 193 passed, 9 drift checks skipped, 19 contracts, and 91 of 91 breaks caught (202 passed with clones and run folder). Against agentd's own resolve() over 7164 paths, E0038's file adapter accepted 405 that open outside the project and this one accepts 0; unsignable event values accepted fall from 27 of 33 to 0 of 30, and reversed reuse reasons caught rise from 0 to 15 of 15. All 4 misfit mockup emit sites are fixed by spec/mockup.patch (24 of 24 running demo events accepted), with no live component run.
- E0045 [data] Typed, read-through settings: wrong values refused 92 of 92 - A repair to the E0038 settings contract (one appended block plus 92 value types read from the running mockup) raises wrong-typed refusals from 0 to 92 of 92, makes get() answer for the 21 part-held settings from the part (never a copy, and reports a part that ignores a lock), refuses undo over an outside change, and fixes aur.gate on (constitution III; owner to confirm). On an empty copy the suite gives 174 passed and 5 drift checks skipped with 86 of 86 breaks caught (179 passed with clones); only fake parts were used.
- E0046 [data] All mockup emit sites now pass the payload check, zero exceptions - Repair to the E0038 master: the mockup was wrong for job.created (2 sites), decision.needed from toasts, and decision.done by reaction, and reaction.add now carries group, index, and kind; the contract was wrong for job.created's leftover wo and n and for setup.done written (int, not list). With tools/mockup_fix.py applied, 52 of 52 literal sites (the old pair refused 5) and 21 of 21 demo payloads (8 refused before) pass; an empty-HOME copy gives 172 passed, 7 drift checks skipped, 71 of 71 breaks, and 31 of 31 events from the real page are accepted. Limits: site payload values are hand-written; the evo, oven, and git push decision toasts were not driven, the git push one has no matching decision.done, and non-decision action toasts now sound like ordinary toasts.

This gate ends in one contracts branch. Entries whose title starts with MASTER are attempts at it; the newest accepted one is the swarm's current answer. Score a check 1 only when that single document meets it with numbers carried in, 0.5 when the board meets it but only across separate entries or entries that disagree with each other, 0 otherwise. If there is no master yet, no check scores above 0.5. Score each check on its content even when no master exists yet (0 if the board does not address it, 0.5 if it does). Do not spend an open question on asking for a master document: the script already gives that job to one cell each round. Each open question names one piece of missing or contradictory content, so that four cells can work on four different gaps.

Canon from earlier gates is in gates/*-canon.md and counts as known.

## What to do

1. Score the swarm's current answer (the active entries, plus canon) against every validation check: 1 met with evidence you checked, 0.5 partly, 0 not met. Open the entry files and re-run evidence where a score depends on it.
2. Write up to 4 open questions that tell the cells where the answer is weakest. Make them different from each other, since each goes to different cells. Use your own words and do not reveal the checks. Keep each one under 600 characters and complete in itself: a cell sees only its own question.

Write JSON to `/home/user/MagnaOS/devtank/run1/rounds/r010/referee/score.json` in exactly this shape:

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


## Orchestrator note

The leading master is E0056. Score the validation checks against E0056.
