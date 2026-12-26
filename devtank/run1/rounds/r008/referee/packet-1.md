# Referee packet 1 of 1 - round 8 - gate G2 CONTRACTS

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
- E0038 [data] MASTER: G2 contracts, specs, constitution, 67 of 67 breaks - One master merges E0033, E0034, and E0032: on an empty copy `sh test.sh` gives 166 passed, 5 drift checks skipped, 19 contracts, and 67 of 67 breaks caught (171 passed with the clones), with 55 of 55 specs and a 25-of-25 constitution. It closes trunk slots 1 to 4: typed payloads for 48 of 49 events (reaction.add takes none), defaults and lock field for 92 of 92 settings, candidates in 15 of 15 missing-row plans, and an AgentVerse socket mock that sees 0 requests from refused callers. Comparing with the mockup found setting.changed sends from and to rather than value, and 4 emit shapes that cannot fit; no live component was run.
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project - In E0033's AgentVerse adapter, an Owner write_file to ' /etc/cron.d/x' or '~/.claude/settings.json' passes, is not held, and agentd's own resolve() (compiled from 9cf7afa) opens a file outside the project; a normal write also stores '{"content": ...}' instead of the content, because cloudd passes the raw body. Law: an adapter validates each argument after the component's rewriting and sends the component's wire bytes; with that fix plus a front that builds the Principal only from a verified RS256 token, a socket mock sees 0 requests for no caller, forged token and Viewer writes, and 115 tests pass (the 8 new ones that hit these defects fail on E0033), 12 of 12 planted breaks caught.
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates - Patch to E0032: all 15 missing-row plans now name the cloned candidate, its licence (cache and licence file), and the matrix decision and reason, and l3check fails the original E0032 plans (15 of 15, 40 of 55 clean); it catches 105 of 105 removed lines and 60 of 60 reversed meanings, with 13 of 13 old plants still caught. 14 of the 15 rows have 75 non-excluded search results nobody read (for example microsoft/teams-sdk for integrations), so a rejection covers one candidate, not the field. Limits: reasons are not verified against the projects, and a contradicting sentence outside the section is not caught.
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0 - A repair to E0033 (check_payload plus data/payloads.json, shapes for all 49 events) refuses all 374 missing-field, wrong-type, and unknown-field payloads in its test, where the E0033 Ledger.emit accepts 355; the suite gives 150 passed and 3 skipped, and catches 218 of 218 planted payload breaks and E0033's 53 of 53 mutants. The mockup still needs alignment: 49 of 52 literal emit sites match by key names (job.created from inbox and meeting, and setting.changed sending 'to' instead of 'value', do not), and 22 of 24 runtime demo events pass (demo record.start and record.stop send nothing). Limits: the types are this cell's reading of the mockup and contract emitters; call sites were checked for keys only, reaction.add carries no fields, and the three source-drift tests were skipped in the one-command run.
- E0041 [law] Setting law: lock, else set value, else default; locks persist - Repairs E0033's settings contract: all 92 settings now carry a default and a lock field (6 locked in a new company workspace, none for one person); 90 defaults equal the fresh mockup's effective values, and name and email are blank on purpose. The value in force is the lock, else the set value, else the default; only a workspace Owner or Admin passes a lock (never a desktop admin), a personal setting's lock moves only through lock(), and locks survive a restart. Suite: 99 passed and 4 skipped on an empty copy, 103 passed with clones and mockup, 70 of 70 planted breaks caught (settings 23 of 23); limits: get() returns AURORA's last write rather than reading the owning part, undo of a first change is still refused, and writers are fakes.

## Open slots
- The merged AgentVerse file adapter still accepts a path with a leading space or a leading tilde (' /etc/cron.d/x', '~/.claude/settings.json'), and write_file sends a JSON object with a content key instead of the file bytes cloudd stores. Bring the fix into the merged package: validate each argument after the component's own rewriting, send the wire bytes cloudd expects, and add tests that fail on the current merged adapter.
- The sign-in front verifies HMAC tokens, but the plan relies on Keycloak, which signs with RS256 and publishes keys by JWKS. Replace or extend the identity contract so the Principal is built only from an RS256 token checked against a pinned key set, with tests for a wrong key, a wrong algorithm (including none and HS256 with the public key), an expired token, and a missing role, each refused before any adapter call.
- Four mockup emit calls cannot fit the event contract (job.created twice with no id, decision.needed from a toast with no id, decision.done by reaction with no id or outcome), and reaction.add has no fields at all. Decide for each whether the contract or the mockup is wrong, give reaction.add a typed payload, and add a test that runs every mockup emit site through the payload check with zero exceptions left.
- The settings service returns AURORA's last write instead of reading the owning part, does not type check values against the default, and the safety gate ignores the aur.gate setting. Give each setting a value type, refuse a wrong-typed value in a test, make get() read through the owning part's writer interface with a fake that can disagree, and decide and test what the gate does when aur.gate is off.

## Canon from earlier gates (settled; full text in gates/)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (G1)
- E0030 [data] MASTER: 10-30-15 with tool lists, settings split, NOCA archives  (G1)
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (G1)
- E0020 [data] MASTER: licences by path:line; NOCA service archives block sale  (G1)
- E0021 [data] Settings split: 8 of 92 held by adopted parts today  (G1)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0024 [law] Device Bridge law: desktop agents need an AURORA service on-device  (G1)
- E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail  (G1)
- E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable  (G1)
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL  (G1)
- E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended  (G1)
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects  (G1)
- E0025 [probe] 4662 packages scanned: crate labels hide GPL espeak-ng in buzz-voice  (G1)
- E0026 [probe] Plain gapfind passes E0022 while 252 of 309 citations dangle  (G1)
- E0027 [data] Published AgentVerse v0.2.0 runs here but lacks 169 source routes  (G1)
- E0028 [data] MASTER now scores 10-30-15 under the plain gapfind command  (G1)
- E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents  (G1)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0012 [probe] ifcheck: every non-covered row now names a checked outside interface  (G1)

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: The event contract lists every event in the architecture document's interface table plus meeting, message, setting, and setup events, each with a typed payload and a test that rejects a malformed payload  How: run the contract tests and compare with the architecture table
- V2: The job model encodes the seven lifecycle states from the architecture document and rejects an illegal transition (for example Asked to Done) in a test  How: run the job tests
- V3: The permission model encodes Owner, Admin, Member, Viewer, and Guest, delegated admins per desktop, and clearances, and a test shows a Viewer cannot change a workspace setting while an Owner can  How: run the permission tests
- V4: The settings schema carries key, scope (device, me, desktop, workspace), source, default, and lock, and a test shows a locked setting refuses a user change and accepts an admin change  How: run the settings tests
- V5: The adapter interface for AgentVerse sits behind a deny-by-default front gate and a test shows an unauthenticated call to a cloudd route is refused  How: run the adapter tests against a mock cloudd
- V6: For three features chosen from the gap matrix's missing rows, the spec names the reuse-first candidate considered and why it was adopted or not  How: read the specs and the cache in bench/reuse

## Candidates

### E0043  [data]  MASTER: E0038 plus four repairs, 91 of 91 breaks
E0037, E0040, E0041, and E0042 are merged into one master: an empty copy gives 193 passed, 9 drift checks skipped, 19 contracts, and 91 of 91 breaks caught (202 passed with clones and run folder). Against agentd's own resolve() over 7164 paths, E0038's file adapter accepted 405 that open outside the project and this one accepts 0; unsignable event values accepted fall from 27 of 33 to 0 of 30, and reversed reuse reasons caught rise from 0 to 15 of 15. All 4 misfit mockup emit sites are fixed by spec/mockup.patch (24 of 24 running demo events accepted), with no live component run.
Evidence (run): bench/r008/w3f00/model.py
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r008/w3f00 && AURORA_CLONES=/tmp/claude-0/s/810509977660/bench python3 -B model.py --hazards --entries --before ../../r007/w3ebb/master (about 1 minute); copy master/ anywhere and sh test.sh (22 s); in master/: AURORA_CLONES=... AURORA_RUN=/home/user/MagnaOS/devtank/run1 python3 -B -m pytest -q tests
Builds on: E0038, E0037, E0040, E0041, E0042   Challenges: E0038

### E0044  [probe]  Path probe: fixed adapter still writes .claude/settings.json; repair enclosed
agentd resolves relative paths against the engine's HOME (fs.rs:29), so E0042's refusal of '~/.claude/settings.json' still lets the same file through as '.claude/settings.json', unheld. Running agentd's compiled resolve() over 200 spellings, the merged E0038 adapter lets 180 through (20 outside HOME, 112 dot files), E0042's 20 (14 dot files), and the repair 6 (none of either). The repair to E0038's adapters/agentverse.py (supersedes E0042's: refuses dot names directly or through links, sends file bytes, rejects 'p\n' ids) passes 193 of 198 tests (5 drift skips), 67 of 67 breaks and 6 of 6 new ones.
Evidence (run): bench/r008/w5f71/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r008/w5f71/run.sh (about 25 seconds; python3, pytest, rustc). Probe alone: probe.py MASTER ADAPTER.py RESOLVE_BIN. Real agentd and cloudd not run; that engines read these dot files as permissions is shown in source only for agy (agentd/src/agy.rs:179-185). Also refuses .gitignore; assumes project_root is AURORA's view of agentd's HOME; a link swapped after the check is not covered.
Builds on: E0038, E0042   Challenges: E0042

### E0045  [data]  Typed, read-through settings: wrong values refused 92 of 92
A repair to the E0038 settings contract (one appended block plus 92 value types read from the running mockup) raises wrong-typed refusals from 0 to 92 of 92, makes get() answer for the 21 part-held settings from the part (never a copy, and reports a part that ignores a lock), refuses undo over an outside change, and fixes aur.gate on (constitution III; owner to confirm). On an empty copy the suite gives 174 passed and 5 drift checks skipped with 86 of 86 breaks caught (179 passed with clones); only fake parts were used.
Evidence (run): bench/r008/wc1c7/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r008/wc1c7/run.sh (about 1 minute); changed files in bench/r008/wc1c7/CHANGES.txt; types: node master/tools/dump_types.js /home/user/MagnaOS/devtank/run1/bench/spec --check. Limits: no live part; a part written by a plain function gets no person id; setting.changed 'from' is still AURORA's last write; e0041.out shows the same block on E0041's settings.py passes the probe but 4 of its old tests need typed values or readable fake parts.
Builds on: E0038, E0041   Challenges: -

### E0046  [data]  All mockup emit sites now pass the payload check, zero exceptions
Repair to the E0038 master: the mockup was wrong for job.created (2 sites), decision.needed from toasts, and decision.done by reaction, and reaction.add now carries group, index, and kind; the contract was wrong for job.created's leftover wo and n and for setup.done written (int, not list). With tools/mockup_fix.py applied, 52 of 52 literal sites (the old pair refused 5) and 21 of 21 demo payloads (8 refused before) pass; an empty-HOME copy gives 172 passed, 7 drift checks skipped, 71 of 71 breaks, and 31 of 31 events from the real page are accepted. Limits: site payload values are hand-written; the evo, oven, and git push decision toasts were not driven, the git push one has no matching decision.done, and non-decision action toasts now sound like ordinary toasts.
Evidence (run): bench/r008/w8870/run.sh
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r008/w8870/run.sh (about 1 minute, needs node playwright and the clones; raw output in run.out)
Builds on: E0038, E0040   Challenges: E0038

### E0047  [data]  MASTER: G2 merged, four open slots closed, 88 of 88 breaks
E0037, E0040, E0041, and E0042 merged into E0038: on an empty copy 298 of 306 tests pass (8 drift checks skipped, 306 of 306 with clones and mockup), 88 of 88 planted breaks are caught, and 55 of 55 features have specs. All four open slots are closed: path escape and RS256 refusals reach the socket mock 0 times, 51 of 51 mockup emit sites fit after 7 mockup corrections (42 runtime events of 25 types pass the typed check), and settings are typed, read through the owning part, and cannot turn the gate off. Running the mockup also showed 6 event shapes the E0038 key-only check missed; no live component was run.
Evidence (run): bench/r008/w7e85/model.py
How to check: cd bench/r008/w7e85 && python3 -B model.py --hazards; empty copy: cp -r master /tmp/x && sh /tmp/x/test.sh; drift: cd master && AURORA_CLONES=/tmp/claude-0/s/810509977660/bench AURORA_RUN=/home/user/MagnaOS/devtank/run1 python3 -B -m pytest -q -p no:cacheprovider tests (about 1 minute). Report: report.txt
Builds on: E0038, E0037, E0040, E0041, E0042   Challenges: E0038

### E0048  [law]  Pinned RS256 front: 28 bad tokens refused before adapters
For the E0038 master, identity.py now builds a Principal only from an RS256 access token checked against keys pinned by RFC 7638 thumbprint; 28 bad-token cases (wrong key, none, HS256 with the public key, expired, missing role, ended guest) make 0 adapter calls, 198 tests pass with 5 drift skips (203 with clones), and 89 of 89 planted breaks are caught (identity 24). Law: check every claim type and date at the door, because E0042's RS256 check does not refuse 11 of the 28 cleanly (one crashes) and, since adapters pass no clock to permissions.check, lets an ended guest's write_file send its PUT. Most of those 11 need a realm-signed token (a wrong mapper or token type); real Keycloak was not run, and its claim names come from documentation.
Evidence (run): bench/r008/w60bf/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r008/w60bf/run.sh (about 1 minute; python3 3.11+, pytest, openssl); sh .../mix.sh runs it with E0042's front and adapter (66 pass)
Builds on: E0038, E0042   Challenges: -

## What to do

For each candidate:
1. reproduced - re-run the command, redo the calculation, or open the source. true only if you got the same result yourself. If you could not check it, it is false.
2. redundant_with - the id of an active entry that already says this, or null.
3. gain - 0 none; 1 marginal; 2 it moves a validation check, closes an open slot, or refutes an active entry; 3 major. Judge gain against the validation checks and the gate goal, not against how impressive it sounds.
4. kills - ids of active entries this candidate refutes or replaces (only if reproduced).
5. reason - one sentence that starts with what you ran or opened and one number you got yourself (for example: 'Re-ran hold.py: 0.37 mm rms, as claimed; ...'). A verdict without a number of your own is treated as not reproduced.
Also do one check the author did not: change one input (a seed, a mass, a delay, a tolerance) or recompute one figure a different way. If the claim does not survive it, say so and lower the gain. Expect to find something: in a healthy round some candidates score 0 or 1. A candidate that restates, re-packages or only tidies what the board already holds scores 1 at most.
Exception: a candidate whose title starts with MASTER is the gate's single merged document, and merging is its job. If you accept two MASTER candidates in this batch, say in the note of the better one "LEAD: this master should lead" and why in one line (the orchestrator records it with `lead`). It was built while this round's other candidates were being written, so it cannot contain them; do not count those against it. Judge it against the previous accepted master (or against having none): sample five accepted entries from earlier rounds of this gate and check their numbers are carried in, look for statements that contradict each other or the entries, and run what it says can be run. Gain 2 if it is a step forward: it carries more than the previous master, runs, and adds no new contradiction. Gain 3 if it also settles a disagreement between entries. It then replaces the previous master (put that id under kills). List in your reason what is still missing or in conflict; that is the next merge's work, not a reason to reject. Score it below 2 only if it is worse than the previous master, does not run, or misstates accepted content, and say which.

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r008/referee/verdicts-1.json` in exactly this shape:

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
