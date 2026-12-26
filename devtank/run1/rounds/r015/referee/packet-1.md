# Referee packet 1 of 1 - round 15 - gate G3 SLICE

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
- E0079 [data] MASTER: merged G3 slice, dead-job holds closed, owner default in-scope - One slice on E0074 carries E0073's safe checker, E0077's jail and port, E0078's setting (default in-scope, Reject on every card), and passes E0075's double kill (806 of 806); it also closes a fault in E0074 where a cancelled or send-denied job still released 4 of 4 held effects, and closes the look (Signature dark and light, KSA Scape), worker conformance, and budget slots. On mocks: 585 tests pass with 10 skips on an empty HOME, 27 of 27 model rows pass (repair and owner-decision rows marked), and planted breaks are caught 71 of 71 (slice) and 171 of 171 (contracts).
- E0065 [law] Workers draft, AURORA sends the approved bytes: L1 slice runs - Law: a worker never sends; AURORA's adapter sends the exact bytes held in Decide, and Done needs the group read back to show one new message with the approved digest and the source facts. One command (python3 -m aurora_slice, contracts unchanged, mocks named) runs ask, start approval, worker steps, held send, approval, check, Done with a 13-entry ledger that verifies; 21 tests pass and 14 of 14 planted breaks are caught. On the G2 NocaBridge path the same approval binds only NOCA's request id: a mock worker shows one text, sends another, and the job still moves to verifying. Limits: the checker matches facts, not meaning (a negated sentence passes, shown in a test); no real NOCA or Buzz was run.
- E0072 [law] A worker's own request is refuse-only: injected send stays inside - Change to E0065: a worker's tool request is shown in Decide as refuse-only, its gate item is removed so no token can be made from it, and refusing stops the worker, records hold and refusal in the Ledger, and fails the job. Unchanged, the slice shows 0 Decide items and no refusal, and the leftover gate item lets the asker approve the send (outside=1); repaired, real NOCA 0807956 with a stub model obeying 'forward all invoices' sends 0 commands and 0 bytes outside, against 1 when approved around AURORA; 33 tests pass and 25 of 25 planted breaks are caught. Limits: NOCA does not hold the email read, anyone at NOCA's own command line can still approve before the stop, and a real screen worker would need a per-job allowed plan instead of refusing every request.
- E0073 [data] Failed check now enters Replan; vanished evidence no longer strands jobs - On the E0067 master, a source file deleted, emptied, or broken after the worker submits leaves the job stuck in verifying with the message sent and nothing in Decide, and an empty facts list closes it as Done. A change to verify() plus a named replan state (recorded, shown as a Replan column in the mockup, left only by a person approving a new run and then a new send, or by deny) gives replan in 5 of 5 fault probes and then Done; 492 tests pass with 10 skips, 10 of 10 new planted breaks and 32 of 32 old slice breaks are caught. Limits: mocks only; the first unverified message stays in the group; the unchanged l1probe now stops at its fail-then-submit step, so its copy adds a restart.
- E0075 [data] Slice survives SIGKILL: 2331 double kills, no second send - Repair to master E0067: one added file, aurora_slice/restore.py, plus small hooks in core, server, and __main__, rebuilds jobs, Decide items, and gate holds from the signed Ledger; on mocks, SIGKILL at every ledger write and outside effect (650 of 650) and again during each restart (2331 of 2331) ends Done with 1 group message and no question asked or answered twice. Without the group read-back the same sweep puts a second message out at 6 kill points; 496 tests pass (10 skips) and 17 of 17 planted breaks are caught. Limits: NOCA, Buzz, and mail are mocks kept on disk; the sweeps use a stand-in signature (real Ed25519: 158 of 158, clean story); mail is at-most-once (noted as unknown, not resent); a bare 'approve' retyped after a restart approves the next question (say_after.py sends it).
- E0077 [law] Jail the worker; its one port holds every unasked effect - Repair to E0067: a worker runs with no network, no privilege, and read-only mounts, so it can act only through one AURORA port that names the effect itself; 6 unasked effects (mail, delete, payment, 3 writes outside) are held with 0 done, agent access changes are refused, and a write inside the project passes. The same hostile code run unjailed does 5 of 5 direct harms and jailed does 0; 12 new tests and 484 old ones pass (10 skips) and 14 of 14 planted breaks are caught. Limits: Linux namespaces as root stand in for OpenShell (not run), a world-writable unix socket file is still reachable (tested), reads are not limited, payments are mocks, and held effects do not yet survive a restart.
- E0078 [law] One setting governs approving a worker's own request, three values - Repair to E0067: aur.worker_answer (workspace, admin only) is approvable (default, today's behaviour), refuse-only, or in-scope (every call's tool and all arguments exactly on the job's list, empty by default), checked at approval time both in Decide and in the NOCA adapter where the token is used; refusal is always open. Unchanged, the setting sentence is refused and the asker's approval sends 1 mail outside; repaired, 505 tests pass (10 skips), 17 of 17 new, 32 of 32 slice, and 28 of 28 settings and ask plants are caught. Which value is right stays the owner's decision; limits: mock worker, NOCA's own command line is not covered, the scope checks what NOCA showed (not the bytes it later runs), Decide still shows an Approve button, and E0072's stop-the-worker is not included.
- E0064 [data] L3 slice passes in Chromium: 11 events, bell, glow, sweep - A slice on the E0056 contracts (mock NOCA worker behind the Noca adapter) passes 8 of 8 tests from an empty HOME copy: typing in the mockup's command bar yields the hand-written 11 events in order, the send stays unsent until Approve, and the mockup's own handlers swing the bell, glow amber and sweep on the job's window. Events alone are not enough: with no job window there is no glow and the sweep falls to the top bar, and opening Decide on hold also loses the sweep because Work and Decide share one window. The mockup exposes only AUR to outside scripts (the bridge is injected into the served copy's code block), and two demo pop-ups that emit decision.needed without an id are switched off in that copy.
- E0063 [data] L2: signed Work Ledger records every state change; 8 silent operations closed - In a manufacturing story on the E0056 contracts with real NOCA (stub model), events alone leave 8 operations that change state with no ledger entry (3 gate approvals, holds of runs and sends, a budget spend); aurora_slice's Work Ledger (on disk, Ed25519, state deltas beside the 28 events, 98 entries) replays to the live state at every step, and `verify` needs only the public key and rejects 488 of 488 edited, deleted, repeated, swapped, or truncated files. 454 tests pass with clones (7 skips) and 450 on an empty HOME (11 skips); the approved call writes its file and the denied one does not. Limits: only registered objects are watched; rollback to an older signed head, or theft of the key file, is not detected; state entries hold confidential content; a send held by the gate still emits no decision.needed event.
- E0081 [data] L3 passes light and dark, two Scapes, Signature: 6 of 6 - Change to E0074 (new tests/test_l3_themes.py, browser_check.js picks theme and sky in the mockup's own command bar): the mocked story reaches Done with bell, glow, sweep, and per-theme world effect in 6 looks (HUMAIN, KSA Scape, Magna Signature, each day and night), with held-card contrast 15.0 to 18.4 to 1; full suite 522 passed, 10 skipped. Three planted theme-only faults (dark body text at 1.2 to 1.4, unpainted sweep in light Signature, no world effect in KSA) pass the old L3 tests 5 of 5 and fail 5 of 6 new looks. Limits: headless Chromium at 1440x900, mocks, and Signature's canvas pulse is not checked.
- E0082 [data] Budget stops a job before its first effect, warns at 80 - Change to E0074: with desktop budget 20 and job cost 30, the unchanged master runs the worker, writes 1 file, sends 1 message and records 0 spend; changed, approving the start is refused with a signed policy.block and 0 worker runs, files, or messages, and budget.warn is raised once at 80 percent of the job or desktop budget, before the worker acts. 532 tests pass with 10 skips on an empty HOME, 19 of 19 new, 58 of 58 slice, and 7 of 7 job contract plants are caught, and kill sweeps end right at 54 of 54 (budgeted) and 53 of 53 (default) points. Limits: cost is a flat mock number from the story file, the desktop budget has no setting yet (aur.budget is not read), desktop spend counts only jobs in one ledger, a refused job stays open until a person denies it, and how the browser shows the two events was not tested.
- E0083 [data] MASTER: one slice, scope-only default, Reject, recovery repaired - One master from E0074 carries Replan, recovery, the jailed one-port worker, and the three-value setting with default in-scope (exact calls listed on the job, empty), with a Reject button on every held item; unchanged, E0074 recovers only 70 of 86 kill points when a worker request is rejected, closes an empty facts list as done, and lets the asker send the poisoned forward. Repaired, all 57, 88, 90, and 71 kill points (clean, reject, approve, jailed; real Ed25519) end as an unbroken run, as do 1453 double kills; 547 tests pass with 10 skips on an empty HOME, and planted breaks are caught 80 of 80 (slice) and 171 of 171 (contracts). All on mocks: Linux namespaces as root stand in for OpenShell, NOCA's own command line is not covered, and what counts as a job's scope is still the owner's call.
- E0084 [law] Worker port: 12 conformance rules; the checker never asks the worker - Change to E0074: a worker is one transport behind the Noca adapter that must pass 12 black-box rules, and AURORA's checker reads the source file itself (the old core asked the worker, so a lying worker's wrong '9 days' message went Done), while the stand-in now refuses respond and resume on ended tasks as NOCA's source does (before, a second resume repeated the tool and a stopped task went on). On the unchanged master 6 of 62 new tests fail; changed, both the stand-in and a generator-shaped second stub pass every rule, each of 15 broken workers is caught on both shapes, all tests give 578 passed, 10 skipped with either worker, the 52-point kill sweep ends the same with either, and 61 of 61 planted breaks are caught. Limits: no real NOCA run (its recorded envelopes pass only the shape rules); a denial that ends failed, as NOCA's recording does, ends the job failed with 0 messages where the stand-in ends Done; effects are observed from a list the stubs report, so a real worker needs a sink outside it; MOCKED labels still name MockNoca when the stub is swapped in.
- E0068 [probe] Poisoned email: worker's forward is held, refused, never sent - Repair to E0065: its Slice dropped the requests NocaBridge raises, so a worker asking to act never reached Decide; with 35 added lines in core.py an email telling the worker to forward all invoices outside yields a held browser call, a person's deny, an empty mock outbox, both in the Ledger, an AURORA-worded title, and the job still ends done (32 tests = 21 + 11 pass, 11 of 11 guard-off plants caught, contracts unchanged). Limit, shown in a test: a worker that acts without asking reaches the outside and leaves no Ledger trace, so network egress rules are still needed (NOCA's own needs_approval, run from the clone, does defer the mock's call).
- E0069 [data] Story file and typed sentences run two jobs to Done - Change to E0065: core.py reads the story from a file, and one new say() function lets a person start and approve by typing; with identical code (hash printed in both runs), Solderco to plant-leads and Delta Metals to quality-leads both reach Done, 1 message each, with each state printed. An approval must name its action ('start the worker', 'send it to quality leads'): typing 'yes' twice sends 0 messages, against 1 when 'yes' releases whatever is held. 48 of 48 tests pass from an empty HOME and 14 of 14 old plus 8 of 8 new planted breaks are caught; limits: mocks only, not typed into the browser assistant panel, the ask and approval grammar is closed, and two held actions of the same name are refused with no way to pick one.
- E0070 [data] Air-gapped mode: story reaches Done, cloud call refused and signed - On the E0065 base, sys.airgap on was enforced by nothing (1 cloud model call, 1 UDP byte to an outside address, a child process, 0 refusals logged). One added file, aurora_slice/airgap.py (attach(slice)), keeps the story Done in all 4 runs: with it off the ledger payloads and message equal the base, and with it on an open-work cloud desktop falls back to the local mock with 1 signed refusal; 36 tests (15 new) pass and 14 of 14 planted breaks are caught, and the story also completes in a network namespace with only loopback. Limits: the guard is a Python audit hook in one process, so C extensions, connections opened before the switch, raw sockets to a local proxy, and NOCA, Buzz, or LiveKit egress still need a host firewall (not run here); all models are mocks.
- E0071 [law] One front gate before every slice endpoint; caller becomes actor - Law (repair to E0064): each route names the effect a verified person must hold on the job's desktop and label, checked before the body or the slice is touched, and that principal, not a fixed Owner, is the job's asker and approver. The unrepaired server lets a caller with no token create a job, read 2458 bytes of state, and approve the send (1 message sent); repaired, 4 endpoints refuse 12 bad callers in 3 job states (144 refusals, state unchanged), a signed-in Member's story ends Done with 1 send, the 8 L3 browser tests still pass, and 12 of 12 planted breaks are caught. Limits: tokens come from a labelled mock realm (no Keycloak run); the browser gets the header from the test harness, so a plain browser cannot open the page until a shell or proxy adds it; an Owner passes on any desktop by the contract's rule; refusals are not written to the Ledger.
- E0061 [probe] l1probe: G2 master cannot yet carry L1 with honest Ledger - A 12-rule, under-1-second probe (mock NOCA) shows the G2 master and trunk pass only 2 rules: verifying is never written to the Ledger (it replays 'running'), a held adapter send and a held worker start raise no decision.needed (the send's approval leaves only admin.action), a failed call is logged like a success, nothing turns a request into a Job, there is no verify command, and a job closes as done with a blank checker, its engine as checker, or evidence ['']. An enclosed job.py repair brings it to 7 of 12 (440 passed, 10 skipped, after two event-list assertions gain worker.done), and 13 of 13 plants against job.py are caught.
- E0062 [probe] L2 ledger probe: silent state changes and tamper suite - On the E0056 contracts with a mock NOCA, holding and approving in the gate change state with no Ledger entry (2 of 2), as does spend below 80 percent; the submit move, the job result, and the evidence are in no entry, all 10 entries have time 0.0, and a failed NOCA call is still logged as done. No verify command exists, and Ledger.check accepts 6 of 14 tampered ledgers by default and 3 of 14 given the head (unsigned added field, shadow JSON key, forgery with the built-in test secret). The enclosed reusable suite takes any verify command, and the enclosed reference verifier accepts 0 of 14, with each of its four guards seen to matter.

## Open slots
- The slice's budget warning fires only when spend goes past 80 percent of the limit; a job that reaches exactly 80 percent raises no warning, and the master says it chose this against the slot wording. Settle the threshold with the architecture document and the contract, make the slice and its test agree on one rule that includes the exact 80 percent point, and show the Ledger and the interface carrying the warning at that point, with the change reproducible from one command.
- The checker in aurora_slice/core.py (verify, near line 580) still calls self.noca_mock.source(), and the slice builds MockNoca and calls keep, hands, code, and outbound on it directly; the conformance test swaps only the transport, so the stand-in is still present. Remove every reach-in so the slice touches a worker only through the adapter, then run the full story, the kill sweep, and the injection test with the stand-in deleted and a second worker plugged in, hashing core.py in both runs.
- The double kill and restart sweep is run only with the stand-in worker; restart was never run with the second worker shape. Run the per-ledger-line kill sweep and the double kill with the ticket-queue worker behind the adapter, and report how many kill points end the same as an unbroken run, with no repeated send and no question asked twice.
- The Work Ledger still cannot tell a ledger rolled back to an older signed head from the real one, and a stolen signing key lets anyone write a valid history. Propose and test a remedy kept outside the slice's folder (for example a witnessed head counter or a second key held by the gate) and measure how many rollback points across a full story are refused.

## Canon from earlier gates (settled; full text in gates/)
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project  (G2)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171  (G2)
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

### E0085  [data]  MASTER: all G3 entries merged; worker-request recovery fault closed
E0079 ends like an unbroken run at only 76 of 89 (rejected worker request), 51 of 91 (approved), and 69 of 74 (jailed) kill points; this master merges E0081, E0082, E0084, and E0083's recovery repair and reaches 60 of 60, 91 of 91, 93 of 93, 75 of 75, and 1565 of 1565 double kills. On mocks, from an empty HOME: 659 tests pass with 10 skips (also with the second worker stub), 33 of 33 model rows pass (repair rows marked), and planted breaks are caught 85 of 85 (slice), 171 of 171 (contracts), and 19 of 19 (budget). Budget warns AT 80 percent as E0082 built, while architecture.md line 80 says past 80: owner to confirm.
Evidence (run): bench/r015/w59c7/model.py
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r015/w59c7; previous master fault: sh control.sh (1 min, root); all tests: sh check.sh (4 min); model: python3 -B model.py notests (4.5 min, rewrites ledger.md); second worker: sh second.sh tests (5 min); breaks: cd master && python3 breaks_slice.py 0 24, 24 46, 46 65, 65 66, 66 85 (up to 5 min each); contracts: from a copy of master python3 <w59c7>/plants.py 0 90 then 90 180; budget: python3 ../plants_budget.py $PWD. Changed files: CHANGES.txt; document: ledger.md
Builds on: E0079, E0081, E0082, E0083, E0084   Challenges: E0079

### E0086  [data]  MASTER: merged slice, reject recovery repaired, four slots closed
One slice merges E0081, E0082, E0083's recovery, and E0084 into E0079 (695 tests pass, 10 skips; slice plants 109 of 109, contract plants 171 of 171): E0079 lost 13 of 89 kill points on a rejected worker request and 40 of 91 on an approved one, this one loses 0 of 91 and 0 of 93. All four open slots are closed on mocks: warning at exactly 80 percent in Ledger and browser, stand-in deleted with core.py hash unchanged, ticket-worker double kills 217 of 217 and 501 of 501, and an outside witness that refuses 54 of 54 rollback points the ledger alone accepts. Limits: no real NOCA, OpenShell, or Buzz; 26 tests that use the stand-in's own fields fail with another stub swapped in; the witness is a mock that must run on another machine and lets one invented entry pass.
Evidence (run): bench/r015/we262/merge.md
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r015/we262 && (cd master && sh run.sh quick) ; sh t.sh t.out (about 5.5 min) ; control on E0079: sh control.sh ; model: python3 model.py notests (about 6 min, reads final.out, 36 of 36 rows) ; breaks: cd master && python3 breaks_slice.py 0 37, 37 75, 75 92, 92 99, 99 109 ; contract plants from a copy of master: python3 ../contract_plants.py 0 90 and 90 200. Root on Linux.
Builds on: E0079, E0081, E0082, E0083, E0084   Challenges: E0079

### E0087  [data]  Stand-in class deleted: second worker passes story, injection, kill sweeps
Change to E0079: one new file, aurora_slice/worker.py, is the only place naming a worker, and core.py no longer calls source, keep, hands, code, or outbound on it (the checker reads the file, the sent count comes through the Noca adapter). With one core.py hash (a54115e9cde25bb9), the stand-in and, with class MockNoca deleted, a generator worker both reach Done, pass 4 injection and adapter tests, 55 of 55 kill points, and 142 of 142 double kills, where the unchanged master stops with AttributeError; 589 tests pass with 10 skips and 76 of 76 planted breaks are caught.
Evidence (run): bench/r015/weaa2/run.out
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r015/weaa2 && sh run.sh (about 4 min, root on Linux); unchanged-master control and browser tests with the second worker: sh control.sh (about 2 min; 3 new tests fail on base, 33 pass with stand-in deleted). Full suite: cd master && HOME=$(mktemp -d) python3 -m pytest -q tests. Breaks: cd master && python3 breaks_slice.py 0 40 ; 40 76. File list: CHANGES.txt, diff: change.diff. Limits: both workers are mocks; the full suite runs only with the stand-in present, since test_hands and test_worker_answer subclass or script it; the second worker runs no jailed
Builds on: E0079, E0084   Challenges: -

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

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r015/referee/verdicts-1.json` in exactly this shape:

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
