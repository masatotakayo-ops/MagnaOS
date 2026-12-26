# Referee packet 1 of 1 - round 11 - gate G3 SLICE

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
(nothing accepted yet)

## Open slots
- (none recorded - find the weakest point of the kept lines)

## Canon from earlier gates (settled; full text in gates/)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project  (G2)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates  (G2)
- E0041 [law] Setting law: lock, else set value, else default; locks persist  (G2)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0049 [probe] Spec Kit analyze: 372 contradictions in E0047, fixed master gives 0  (G2)
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping  (G2)
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters  (G2)
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0  (G2)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (G1)
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (G1)
- E0020 [data] MASTER: licences by path:line; NOCA service archives block sale  (G1)
- E0021 [data] Settings split: 8 of 92 held by adopted parts today  (G1)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0024 [law] Device Bridge law: desktop agents need an AURORA service on-device  (G1)
- E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail  (G1)
- E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable  (G1)
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour  (G1)
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL  (G1)
- E0044 [probe] Path probe: fixed adapter still writes .claude/settings.json; repair enclosed  (G2)
- E0030 [data] MASTER: 10-30-15 with tool lists, settings split, NOCA archives  (G1)
- E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended  (G1)
- E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents  (G1)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects  (G1)
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171  (G2)
- E0057 [data] Policy locks and undos now name their source; E0054 mislabels both  (G2)
- E0058 [data] Open adoptions decided: 35 candidates judged, 0 left open  (G2)
- E0059 [law] Clear approvers and joiners: 10 of 10 leaks close to 0  (G2)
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

### E0061  [probe]  l1probe: G2 master cannot yet carry L1 with honest Ledger
A 12-rule, under-1-second probe (mock NOCA) shows the G2 master and trunk pass only 2 rules: verifying is never written to the Ledger (it replays 'running'), a held adapter send and a held worker start raise no decision.needed (the send's approval leaves only admin.action), a failed call is logged like a success, nothing turns a request into a Job, there is no verify command, and a job closes as done with a blank checker, its engine as checker, or evidence ['']. An enclosed job.py repair brings it to 7 of 12 (440 passed, 10 skipped, after two event-list assertions gain worker.done), and 13 of 13 plants against job.py are caught.
Evidence (run): bench/r011/wce0d/run.out
How to check: bash /home/user/MagnaOS/devtank/run1/bench/r011/wce0d/run.sh ; any slice: python3 bench/r011/wce0d/l1probe.py <dir with aurora_contracts and tests/noca_recorded.json> ; repair in bench/r011/wce0d/repair.diff; tests: cd bench/r011/wce0d/repaired && python3 -m pytest -q tests
Builds on: E0056   Challenges: -

### E0062  [probe]  L2 ledger probe: silent state changes and tamper suite
On the E0056 contracts with a mock NOCA, holding and approving in the gate change state with no Ledger entry (2 of 2), as does spend below 80 percent; the submit move, the job result, and the evidence are in no entry, all 10 entries have time 0.0, and a failed NOCA call is still logged as done. No verify command exists, and Ledger.check accepts 6 of 14 tampered ledgers by default and 3 of 14 given the head (unsigned added field, shadow JSON key, forgery with the built-in test secret). The enclosed reusable suite takes any verify command, and the enclosed reference verifier accepts 0 of 14, with each of its four guards seen to matter.
Evidence (run): bench/r011/w95c7/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r011/w95c7/run.sh (about 3 s, one core, standard library, mock NOCA)
Builds on: E0056   Challenges: -

### E0063  [data]  L2: signed Work Ledger records every state change; 8 silent operations closed
In a manufacturing story on the E0056 contracts with real NOCA (stub model), events alone leave 8 operations that change state with no ledger entry (3 gate approvals, holds of runs and sends, a budget spend); aurora_slice's Work Ledger (on disk, Ed25519, state deltas beside the 28 events, 98 entries) replays to the live state at every step, and `verify` needs only the public key and rejects 488 of 488 edited, deleted, repeated, swapped, or truncated files. 454 tests pass with clones (7 skips) and 450 on an empty HOME (11 skips); the approved call writes its file and the denied one does not. Limits: only registered objects are watched; rollback to an older signed head, or theft of the key file, is not detected; state entries hold confidential content; a send held by the gate still emits no decision.needed event.
Evidence (run): bench/r011/w6d51/run.out
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r011/w6d51 && sh run.sh   (about 3 min); clones: AURORA_CLONES=/tmp/claude-0/s/810509977660/bench python3 -m pytest -q -p no:cacheprovider tests; live: SLICE_LIVE=1 python3 -m pytest -q tests/test_slice_ledger.py -k live
Builds on: E0056   Challenges: -

### E0064  [data]  L3 slice passes in Chromium: 11 events, bell, glow, sweep
A slice on the E0056 contracts (mock NOCA worker behind the Noca adapter) passes 8 of 8 tests from an empty HOME copy: typing in the mockup's command bar yields the hand-written 11 events in order, the send stays unsent until Approve, and the mockup's own handlers swing the bell, glow amber and sweep on the job's window. Events alone are not enough: with no job window there is no glow and the sweep falls to the top bar, and opening Decide on hold also loses the sweep because Work and Decide share one window. The mockup exposes only AUR to outside scripts (the bridge is injected into the served copy's code block), and two demo pop-ups that emit decision.needed without an id are switched off in that copy.
Evidence (run): bench/r011/w389f/run.out
How to check: cd /home/user/MagnaOS/devtank/run1/bench/r011/w389f && sh run.sh -v   (about 30 s; needs node Playwright at /opt/node22; browser observations land in out/*.json)
Builds on: E0056, E0040   Challenges: -

### E0065  [law]  Workers draft, AURORA sends the approved bytes: L1 slice runs
Law: a worker never sends; AURORA's adapter sends the exact bytes held in Decide, and Done needs the group read back to show one new message with the approved digest and the source facts. One command (python3 -m aurora_slice, contracts unchanged, mocks named) runs ask, start approval, worker steps, held send, approval, check, Done with a 13-entry ledger that verifies; 21 tests pass and 14 of 14 planted breaks are caught. On the G2 NocaBridge path the same approval binds only NOCA's request id: a mock worker shows one text, sends another, and the job still moves to verifying. Limits: the checker matches facts, not meaning (a negated sentence passes, shown in a test); no real NOCA or Buzz was run.
Evidence (run): bench/r011/w8c76/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r011/w8c76/run.sh (about 5 seconds; needs Python 3 and pytest); separating test: tests/test_slice.py::test_design_a_binds_the_request_id_not_the_bytes
Builds on: E0059, E0054, E0056, E0008, E0023   Challenges: -

### E0066  [law]  Mock only the transport; sign the mock list into the Ledger
Law for L4: a mock replaces only an adapter's transport, any adapter without one refuses, the mocked and not-run list is read back from signed Ledger entries with observed call counts, and a fence blocks sockets and child processes in the engine. Run here on the unchanged E0056 adapters: the manufacturing request holds, then ends done on approve (failed on deny) with NOCA (replaying real recorded output), Buzz, and Hover stood in and seven adapters sealed; 18 of 18 tests pass and 14 of 14 planted breaks are caught. Limits: no browser, no Ask intake, a one-line checker, and the fence does not cover the browser or C extensions.
Evidence (run): bench/r011/w57d2/run.out
How to check: sh /home/user/MagnaOS/devtank/run1/bench/r011/w57d2/run.sh (about 5 seconds; python3 with pytest; also run from a copy of the folder, output in empty.out). Code: aurora_slice/mocks.py, aurora_slice/demo.py, tests/test_mocks.py, breaks_mocks.py.
Builds on: E0056, E0042   Challenges: -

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

Write your result as JSON to `/home/user/MagnaOS/devtank/run1/rounds/r011/referee/verdicts-1.json` in exactly this shape:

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
