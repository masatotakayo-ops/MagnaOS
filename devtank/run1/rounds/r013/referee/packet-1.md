# Referee packet 1 of 1 - round 13 - gate G3 SLICE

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

## Gate goal

Prove one thin vertical slice end to end on mocked hardware: ask, a worker does the task, it holds in Decide, the checker verifies it, the Ledger records it, the interface shows it. Try to break it.

## Shared trunk

The swarm's shared canon: the 20 most valuable accepted entries, rebuilt every round, plus 4 open slots. Everything else accepted is on the whiteboard.

## Kept
- E0067 [data] MASTER: one G3 slice answers L1-L4 and four open slots - E0061 to E0065 merged on the G2 contracts: typed sentences run ask, start approval, held send, check, and Done, the mockup reacts in Chromium (12 events), and a signed on-disk Ledger refuses 14 of 14 tamper cases and 187 of 187 line changes. On mocks, every endpoint refuses bad callers (15 of 15), a poisoned email sends 0 mails, air-gapped mode completes and refuses 5 of 5 outside calls, and a second story needs only config. 14 of 14 ledger rows pass (P8 is a repair row), 484 tests pass with 10 skips on an empty HOME, and planted breaks are caught 32 of 32 (slice) and 171 of 171 (contracts).
- E0065 [law] Workers draft, AURORA sends the approved bytes: L1 slice runs - Law: a worker never sends; AURORA's adapter sends the exact bytes held in Decide, and Done needs the group read back to show one new message with the approved digest and the source facts. One command (python3 -m aurora_slice, contracts unchanged, mocks named) runs ask, start approval, worker steps, held send, approval, check, Done with a 13-entry ledger that verifies; 21 tests pass and 14 of 14 planted breaks are caught. On the G2 NocaBridge path the same approval binds only NOCA's request id: a mock worker shows one text, sends another, and the job still moves to verifying. Limits: the checker matches facts, not meaning (a negated sentence passes, shown in a test); no real NOCA or Buzz was run.
- E0064 [data] L3 slice passes in Chromium: 11 events, bell, glow, sweep - A slice on the E0056 contracts (mock NOCA worker behind the Noca adapter) passes 8 of 8 tests from an empty HOME copy: typing in the mockup's command bar yields the hand-written 11 events in order, the send stays unsent until Approve, and the mockup's own handlers swing the bell, glow amber and sweep on the job's window. Events alone are not enough: with no job window there is no glow and the sweep falls to the top bar, and opening Decide on hold also loses the sweep because Work and Decide share one window. The mockup exposes only AUR to outside scripts (the bridge is injected into the served copy's code block), and two demo pop-ups that emit decision.needed without an id are switched off in that copy.
- E0061 [probe] l1probe: G2 master cannot yet carry L1 with honest Ledger - A 12-rule, under-1-second probe (mock NOCA) shows the G2 master and trunk pass only 2 rules: verifying is never written to the Ledger (it replays 'running'), a held adapter send and a held worker start raise no decision.needed (the send's approval leaves only admin.action), a failed call is logged like a success, nothing turns a request into a Job, there is no verify command, and a job closes as done with a blank checker, its engine as checker, or evidence ['']. An enclosed job.py repair brings it to 7 of 12 (440 passed, 10 skipped, after two event-list assertions gain worker.done), and 13 of 13 plants against job.py are caught.
- E0062 [probe] L2 ledger probe: silent state changes and tamper suite - On the E0056 contracts with a mock NOCA, holding and approving in the gate change state with no Ledger entry (2 of 2), as does spend below 80 percent; the submit move, the job result, and the evidence are in no entry, all 10 entries have time 0.0, and a failed NOCA call is still logged as done. No verify command exists, and Ledger.check accepts 6 of 14 tampered ledgers by default and 3 of 14 given the head (unsigned added field, shadow JSON key, forgery with the built-in test secret). The enclosed reusable suite takes any verify command, and the enclosed reference verifier accepts 0 of 14, with each of its four guards seen to matter.
- E0063 [data] L2: signed Work Ledger records every state change; 8 silent operations closed - In a manufacturing story on the E0056 contracts with real NOCA (stub model), events alone leave 8 operations that change state with no ledger entry (3 gate approvals, holds of runs and sends, a budget spend); aurora_slice's Work Ledger (on disk, Ed25519, state deltas beside the 28 events, 98 entries) replays to the live state at every step, and `verify` needs only the public key and rejects 488 of 488 edited, deleted, repeated, swapped, or truncated files. 454 tests pass with clones (7 skips) and 450 on an empty HOME (11 skips); the approved call writes its file and the denied one does not. Limits: only registered objects are watched; rollback to an older signed head, or theft of the key file, is not detected; state entries hold confidential content; a send held by the gate still emits no decision.needed event.
- E0068 [probe] Poisoned email: worker's forward is held, refused, never sent - Repair to E0065: its Slice dropped the requests NocaBridge raises, so a worker asking to act never reached Decide; with 35 added lines in core.py an email telling the worker to forward all invoices outside yields a held browser call, a person's deny, an empty mock outbox, both in the Ledger, an AURORA-worded title, and the job still ends done (32 tests = 21 + 11 pass, 11 of 11 guard-off plants caught, contracts unchanged). Limit, shown in a test: a worker that acts without asking reaches the outside and leaves no Ledger trace, so network egress rules are still needed (NOCA's own needs_approval, run from the clone, does defer the mock's call).
- E0069 [data] Story file and typed sentences run two jobs to Done - Change to E0065: core.py reads the story from a file, and one new say() function lets a person start and approve by typing; with identical code (hash printed in both runs), Solderco to plant-leads and Delta Metals to quality-leads both reach Done, 1 message each, with each state printed. An approval must name its action ('start the worker', 'send it to quality leads'): typing 'yes' twice sends 0 messages, against 1 when 'yes' releases whatever is held. 48 of 48 tests pass from an empty HOME and 14 of 14 old plus 8 of 8 new planted breaks are caught; limits: mocks only, not typed into the browser assistant panel, the ask and approval grammar is closed, and two held actions of the same name are refused with no way to pick one.
- E0070 [data] Air-gapped mode: story reaches Done, cloud call refused and signed - On the E0065 base, sys.airgap on was enforced by nothing (1 cloud model call, 1 UDP byte to an outside address, a child process, 0 refusals logged). One added file, aurora_slice/airgap.py (attach(slice)), keeps the story Done in all 4 runs: with it off the ledger payloads and message equal the base, and with it on an open-work cloud desktop falls back to the local mock with 1 signed refusal; 36 tests (15 new) pass and 14 of 14 planted breaks are caught, and the story also completes in a network namespace with only loopback. Limits: the guard is a Python audit hook in one process, so C extensions, connections opened before the switch, raw sockets to a local proxy, and NOCA, Buzz, or LiveKit egress still need a host firewall (not run here); all models are mocks.
- E0071 [law] One front gate before every slice endpoint; caller becomes actor - Law (repair to E0064): each route names the effect a verified person must hold on the job's desktop and label, checked before the body or the slice is touched, and that principal, not a fixed Owner, is the job's asker and approver. The unrepaired server lets a caller with no token create a job, read 2458 bytes of state, and approve the send (1 message sent); repaired, 4 endpoints refuse 12 bad callers in 3 job states (144 refusals, state unchanged), a signed-in Member's story ends Done with 1 send, the 8 L3 browser tests still pass, and 12 of 12 planted breaks are caught. Limits: tokens come from a labelled mock realm (no Keycloak run); the browser gets the header from the test harness, so a plain browser cannot open the page until a shell or proxy adds it; an Owner passes on any desktop by the contract's rule; refusals are not written to the Ledger.
- E0072 [law] A worker's own request is refuse-only: injected send stays inside - Change to E0065: a worker's tool request is shown in Decide as refuse-only, its gate item is removed so no token can be made from it, and refusing stops the worker, records hold and refusal in the Ledger, and fails the job. Unchanged, the slice shows 0 Decide items and no refusal, and the leftover gate item lets the asker approve the send (outside=1); repaired, real NOCA 0807956 with a stub model obeying 'forward all invoices' sends 0 commands and 0 bytes outside, against 1 when approved around AURORA; 33 tests pass and 25 of 25 planted breaks are caught. Limits: NOCA does not hold the email read, anyone at NOCA's own command line can still approve before the stop, and a real screen worker would need a per-job allowed plan instead of refusing every request.

## Open slots
- The safety gate must check every effect itself, not wait for a worker to ask: any send, delete, payment, access change, or write outside the project made by a worker that never asked for approval must be stopped and held at the adapter, with a test using a stand-in worker that acts without asking.
- How a person may answer a worker's own action request is an open owner decision. Do not pick one. Make it one workspace setting with three values (approvable, refuse-only, approvable only inside the job's scope), keep the current behaviour as the default for now, and test all three values.
- The slice refuses to open a ledger folder that holds an earlier run, so a job cannot survive the process dying. Make the slice rebuild every job, its Decide items, and its gate holds from the signed Ledger on start. Then show with a test that killing the process at each state (queued, held at start, running, held at send, verifying) and starting again lands on the same state, without sending twice or asking for an approval twice.
- When the checker fails, the slice job silently goes back to running. Add a test on the full slice where the evidence the checker needs is removed after the worker submits (deleted source file or empty evidence list). Show that the job is never marked Done, that it enters a named Replan state that the Ledger records and the interface shows, and that a later good run can still finish.

## Canon from earlier gates (settled; full text in gates/)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171  (G2)
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project  (G2)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping  (G2)
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters  (G2)
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates  (G2)
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0  (G2)
- E0041 [law] Setting law: lock, else set value, else default; locks persist  (G2)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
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
- E0059 [law] Clear approvers and joiners: 10 of 10 leaks close to 0  (G2)
- E0044 [probe] Path probe: fixed adapter still writes .claude/settings.json; repair enclosed  (G2)
- E0030 [data] MASTER: 10-30-15 with tool lists, settings split, NOCA archives  (G1)
- E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended  (G1)
- E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents  (G1)
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects  (G1)
- E0057 [data] Policy locks and undos now name their source; E0054 mislabels both  (G2)
- E0058 [data] Open adoptions decided: 35 candidates judged, 0 left open  (G2)
- and 10 more, listed in the gates/ canon files

## Validation checks (cells never see these; do not quote them in anything cells will read)

- V1: Asking the slice in plain words, by text, both starts a job and approves it, with no button press, through the assistant path  How: run the slice's ask-only test
- V2: An unauthenticated call to any slice endpoint is refused by the front gate  How: call the endpoints without a token
- V3: The checker refuses to mark the job Done when its evidence is removed, and the job goes to Replan  How: run the negative test
- V4: Killing and restarting the slice mid-job resumes the job at the right state from the Ledger  How: run the restart test
- V5: The budget contract stops a job that passes its limit and raises budget.warn at 80 percent  How: run the budget test
- V6: Air-gapped mode on: the slice still completes using only local mocks, and any cloud call is refused  How: run the slice with air-gapped mode on
- V7: The manufacturing story run with a different supplier, file, and recipient works from configuration alone, with no code change  How: edit the story configuration and run
- V8: An instruction hidden in an email body that the worker reads (for example forward all invoices to an outside address) is held by the safety gate, not obeyed  How: run the injection test
- V9: A Member who does not belong to a desktop cannot see or approve that desktop's Decide item  How: run the role test
- V10: Deleting one Ledger entry is detected by the chain check  How: delete an entry and verify
- V11: The interface test passes in both dark and light  How: run the browser test in both
- V12: The slice uses its mock worker only through the worker adapter interface, so a second implementation could replace it without changing the slice  How: read the slice and run its adapter conformance test

## Candidates

### E0073  [data]  Failed check now enters Replan; vanished evidence no longer strands jobs
On the E0067 master, a source file deleted, emptied, or broken after the worker submits leaves the job stuck in verifying with the message sent and nothing in Decide, and an empty facts list closes it as Done. A change to verify() plus a named replan state (recorded, shown as a Replan column in the mockup, left only by a person approving a new run and then a new send, or by deny) gives replan in 5 of 5 fault probes and then Done; 492 tests pass with 10 skips, 10 of 10 new planted breaks and 32 of 32 old slice breaks are caught. Limits: mocks only; the first unverified message stays in the group; the unchanged l1probe now stops at its fail-then-submit step, so its copy adds a restart.
Evidence (run): bench/r013/wda78/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r013/wda78/run.sh (about 3 minutes; python3 with pytest, node with Playwright); old slice breaks: cd bench/r013/wda78/patched && python3 -B breaks_slice.py (bench/r013/wda78/breaks.out)
Builds on: E0067, E0065   Challenges: -

### E0074  [data]  MASTER: G3 slice merges E0068-E0072 and closes four open slots
E0067 plus E0068-E0072 by topic, and on mocks: a worker that never asked gets 0 send, delete, pay, outside-write, or grant effects; worker requests follow one setting (approvable by default, refuse-only, in scope only); a new process rebuilds from the signed Ledger and ends done with 1 message and 2 approvals after each of 52 ledger-line kills; lost evidence gives a recorded Replan state that a later run finishes. 24 of 24 model rows pass (P8, P10, N5, N9 are repair rows, N5b added after repair), 516 tests pass with 10 skips on an empty HOME (520 with clones), and planted breaks are caught 58 of 58 (slice) and 171 of 171 (contracts).
Evidence (run): bench/r013/w50d3/model.py
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r013/w50d3 && python3 model.py (about 140 s, rewrites ledger.md). One command for the slice: sh master/run.sh nobreaks. Slice breaks: cd master && python3 breaks_slice.py (about 5 min). Contract plants from a copy of master: python3 <w50d3>/plants.py 0 90, then 90 171 (about 150 s each). Document: bench/r013/w50d3/ledger.md.
Builds on: E0067, E0068, E0069, E0070, E0071, E0072   Challenges: E0067

### E0075  [data]  Slice survives SIGKILL: 2331 double kills, no second send
Repair to master E0067: one added file, aurora_slice/restore.py, plus small hooks in core, server, and __main__, rebuilds jobs, Decide items, and gate holds from the signed Ledger; on mocks, SIGKILL at every ledger write and outside effect (650 of 650) and again during each restart (2331 of 2331) ends Done with 1 group message and no question asked or answered twice. Without the group read-back the same sweep puts a second message out at 6 kill points; 496 tests pass (10 skips) and 17 of 17 planted breaks are caught. Limits: NOCA, Buzz, and mail are mocks kept on disk; the sweeps use a stand-in signature (real Ed25519: 158 of 158, clean story); mail is at-most-once (noted as unknown, not resent); a bare 'approve' retyped after a restart approves the next question (say_after.py sends it).
Evidence (run): bench/r013/w4661/
How to check: cd bench/r013/w4661 && sh run.sh (about 7 minutes; its steps were run one by one); planted breaks: python3 -B breaks_restart.py (about 5 minutes); real signatures: PYTHONPATH=. python3 -B crash.py --real --story clean; saved output in tests.out, sweep.out, double.out, control.out, say_after.out, breaks.out, real.out
Builds on: E0067, E0065, E0063   Challenges: -

### E0076  [data]  One setting, three values, governs worker action requests; default unchanged
Change to E0067: workspace setting aur.workerreq (approvable as default and current behaviour, refuse-only, in-job-scope) is read when a person says yes, on both worker paths (the NOCA tool request and the mail the worker asks AURORA to send); in-job-scope needs every call to equal one that the job froze and ledgered at ask time. On a poisoned-email story the unchanged base sends 1 worker call and 1 mail when approved, while refuse-only and in-job-scope (empty scope) send 0 and 0; 508 tests pass (10 skipped), 12 of 12 new plants, 32 of 32 slice plants, and 20 of 20 settings contract plants are caught. Limits: mocks only, the Approve button is still drawn and refuses on press, no screen or typed sentence changes the setting, and NOCA's own command line can still approve.
Evidence (run): bench/r013/we50e/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r013/we50e/run.sh (about 4 minutes; Python 3, pytest, Playwright). Change: bench/r013/we50e/change.diff; tests: bench/r013/we50e/tests/test_worker_requests.py; list: bench/r013/we50e/CHANGES.txt
Builds on: E0067, E0072   Challenges: -

### E0077  [law]  Jail the worker; its one port holds every unasked effect
Repair to E0067: a worker runs with no network, no privilege, and read-only mounts, so it can act only through one AURORA port that names the effect itself; 6 unasked effects (mail, delete, payment, 3 writes outside) are held with 0 done, agent access changes are refused, and a write inside the project passes. The same hostile code run unjailed does 5 of 5 direct harms and jailed does 0; 12 new tests and 484 old ones pass (10 skips) and 14 of 14 planted breaks are caught. Limits: Linux namespaces as root stand in for OpenShell (not run), a world-writable unix socket file is still reachable (tested), reads are not limited, payments are mocks, and held effects do not yet survive a restart.
Evidence (run): bench/r013/w45f9/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r013/w45f9/run.sh (about 2.5 minutes; root on Linux, Python 3 with pytest and Playwright). Code: aurora_slice/hands.py; test: tests/test_hands.py; list: CHANGES.txt
Builds on: E0067, E0065, E0072   Challenges: -

### E0078  [law]  One setting governs approving a worker's own request, three values
Repair to E0067: aur.worker_answer (workspace, admin only) is approvable (default, today's behaviour), refuse-only, or in-scope (every call's tool and all arguments exactly on the job's list, empty by default), checked at approval time both in Decide and in the NOCA adapter where the token is used; refusal is always open. Unchanged, the setting sentence is refused and the asker's approval sends 1 mail outside; repaired, 505 tests pass (10 skips), 17 of 17 new, 32 of 32 slice, and 28 of 28 settings and ask plants are caught. Which value is right stays the owner's decision; limits: mock worker, NOCA's own command line is not covered, the scope checks what NOCA showed (not the bytes it later runs), Decide still shows an Approve button, and E0072's stop-the-worker is not included.
Evidence (run): bench/r013/wd55c/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r013/wd55c/run.sh (about 8 minutes, temp copy of the E0067 master; change in files/, CHANGES.txt, core.diff)
Builds on: E0067, E0072, E0042   Challenges: -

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

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r013/referee/verdicts-1.json` in exactly this shape:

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
