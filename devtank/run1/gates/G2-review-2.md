# Gate G2 CONTRACTS - PASSED

Sealed checks passed: 7 of 7. Round 10. 2026-12-26 05:10

# Examiner report, gate G2 CONTRACTS

Artifact judged: E0056, `bench/r010/w4b5e/model.py` and the package it runs (`bench/r010/w4b5e/master`). Everything was re-run on a copy at `/tmp/g2x/w4b5e`, never in place, one run at a time.

Independent runs:
- `pytest tests` on the copied master: 440 passed, 10 skipped (the drift tests), 34.7 s.
- Drift tests with `AURORA_CLONES` set to the pinned clones and `AURORA_RUN` set: 10 of 10 passed (83 s), so 450 of 450 with clones, including the real NOCA CLI with a stub model.
- `python3 model.py` on the copy (empty HOME): 440 of 450 passed, 21 contracts, 171 of 171 planted breaks caught, RESULT: PASS. This matches the entry's claims.

## Sealed checks

- S1 PASS. `test_noca_approval_request_holds_the_job_and_approving_resumes_it` (tests/test_adapters.py:479) feeds a recorded NOCA approval request through `NocaBridge`: the job goes to held, the ledger shows worker.held then decision.needed, one Decide item is produced, a viewer, an agent, and an unrelated member are refused, and the owner's approve sends `respond --decision=approve` and `resume`, after which the job moves on (decision.done, worker.released). It passed in my run; the live NOCA drift test (approve writes the file, deny does not) also passed.
- S2 PASS. `test_only_the_checker_marks_done_and_only_with_evidence` and `test_no_shortcut_to_done` (tests/test_job.py:27, 35) pass: a worker cannot mark Done, and the checker with empty evidence is refused (BadMove), state stays verifying. My own probe confirmed `[]` and `None` are rejected. Weakness noted, not fatal: evidence of `[""]` or `["  "]` is accepted and the job becomes done, so blank evidence strings slip through.
- S3 PASS. `test_refused_before_the_relay` cases "guest reads a classified group" (even with the Personnel grant and membership) and "agent without clearance, confidential artifact, open group" both raise Refused and the socket relay mock sees 0 requests; `test_a_guest_is_never_cleared_for_anything_classified` and `test_classification_follows_data` cover the same at the permission model. All passed.
- S4 PASS. `test_ask_turns_on_quiet_hours_at_10_pm_then_undoes_it` (tests/test_ask.py:14): "Turn on quiet hours at 10 pm." sets me.quietFrom 1200 to 1320 and me.quiet to true, both history rows carry source `ask` (the earlier screen change carries `settings`), undo restores 1200 and false, and a second undo is refused. Passed; the 13 Ask tests also show undo is refused after a later screen change.
- S5 PASS. `test_a_group_with_an_agent_maps_to_a_buzz_type_that_takes_agents` (tests/test_adapters.py:356) maps an owner plus agent group to a private Buzz `stream` with the AURORA service added as admin and the agent added with role bot, signed by the service; Buzz type `group` is refused; 9 people including the caller stay a DM, a tenth person or an agent beside two people becomes a private stream. The Buzz facts are bound by `test_buzz_still_caps_people_not_agents_and_opens_streams_by_default` (tests/test_drift.py:81), which read the clone and passed; I confirmed the lines myself: `buzz-db/src/store/dm.rs:69` (`MAX_DM_PEOPLE: usize = 9`), dm.rs:105 (agents not counted), dm.rs:366 (two-party direct rule), and `buzz-relay/src/handlers/groups.rs:51` ("a group's members must be people, not agents"); specs and the matrix cite dm.rs:69 and groups.rs:331.
- S6 PASS. `test_agentverse_paths` (tests/test_adapters.py:97) refuses a write through a dangling symlink, an upward link, a sibling link, `../x`, and an absolute path, with 0 requests sent, while `a/b.txt` goes through. My own probe of `safe_path` refused a dangling link in a subfolder, a path under it, and a two-link chain ending in a missing target outside the project (3 of 3 refused, the control allowed).
- S7 PASS. 576 task lines across 55 tasks.md files; every one carries a story tag or names an `aurora_contracts` module, and the master's own test_specs passes. I ran the Spec Kit analyze procedure by hand on three specs I chose: groups, decide, and files. Contradictions found: 0 in groups, 0 in decide, 0 in files (3 of 3 clean). Non-contradiction findings, all MEDIUM coverage or underspecification: decide FR-002 names Buzz kind 46030 but the plan's contract list and T002 omit `adapters.buzz`; groups plan says records are keyed by the job model but does not list `aurora_contracts.job`; files has no task for the G1 dangling-symlink risk (the adapter covers it, the spec does not mention it). No placeholders or constitution conflicts.

Passed: 7 of 7 (6 needed).

## Kill criteria

- A feature that no adopted component provides and that cannot be built as an AURORA service from outside: not met. Nothing in this gate shows such a feature; the contracts for every adopted component are adapters through public interfaces, and the specs map all 55 features to a component or AURORA service.
- AgentVerse cannot serve as the base at all: not met. G1 canon (E0011, E0020) records AgentVerse as Apache-2.0 or MIT with copyleft parts run as separate images, and this gate's AgentVerse adapter tests pass against its public routes; KVM is labelled not run here, not shown impossible.

## Limits of this examination
No live Buzz, LiveKit, Keycloak, or cloudd were run; NOCA ran with a stub model. The analyze run was done by following analyze.md by hand, without the Spec Kit prerequisite script.

RESULT passed=7 total=7 killed=no
