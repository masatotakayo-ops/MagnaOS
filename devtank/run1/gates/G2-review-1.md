# Gate G2 CONTRACTS - FAILED

Sealed checks passed: 2 of 7. Round 8. 2026-12-26 02:07

# Examiner report - gate G2 CONTRACTS

Artifact judged: E0047, the master package at `bench/r008/w7e85/master` (driven by `bench/r008/w7e85/model.py`). Other entries were read as supporting evidence only.

How it was run: the master was copied to `/tmp/g2x` and `sh test.sh` was run there once (empty copy, no clones): 298 of 306 tests passed, 8 drift checks skipped, 19 contracts, 88 of 88 planted breaks caught, RESULT: PASS. This matches the entry's claim. Every check below was then tested against that copy, with targeted pytest runs and small direct calls where the check needed them.

## Sealed checks

- S1 FAIL. No test has a mock NOCA worker emit an approval request that the adapter turns into worker.held and a Decide item. `adapters/noca.py` only builds outbound command lines (run, status, events, pause, stop, respond) and maps no inbound event. In `tests/test_job.py`, worker.held comes from calling `Job.hold()` directly and release comes from `Job.release()`, with no adapter and no Decide item involved. No mock emitter exists in the suite either, so the fallback does not apply. Matching tests found: 0.
- S2 PASS. `tests/test_job.py::test_only_the_checker_marks_done_and_only_with_evidence` refuses `check("checker", True, [])` with BadMove ("done needs evidence") and leaves the job in verifying. It also refuses the job's own agent acting as checker. It passes in the 9 of 9 job tests, and the job contract has 7 of 7 planted breaks caught.
- S3 FAIL. Neither case is in a test. `test_classification_follows_data` uses a Member to show a confidential read is refused, and a cleared Member to show a confidential write into an open target is refused. No test uses a Guest or an agent, and the permission model has no notion of groups. When I called the model directly, both cases were refused, but only by the general clearance rule ("clearance too low"). A Guest given confidential clearance was allowed to read confidential data. The check asks for tests, so this counts as not met.
- S4 FAIL. `settings.py` writes every change with src "settings" (and "lock" or "unlock"). No source Ask exists, no natural-language request is routed to the settings contract (`Settings.find` is only a substring search), and no test records an Ask change and undoes it. grep found 0 occurrences of an Ask source in the contracts or tests. Undo itself works (tests 139 and 149).
- S5 FAIL. `test_buzz_events` passes. It refuses Buzz type "group" for an AURORA group and accepts "forum". It accepts a direct message with 8 others and refuses one with 9 or with 0. It adds an agent with role bot. But it does not map one AURORA group that has an agent member onto a channel, and it cites no Buzz source line for the two facts it relies on. Its only citation check is that each operation's surface ref starts with "buzz/". Those refs (kind.rs lines 58, 426, 434, 611, 640, and 652 at commit 82f5941, all verified) are kind constants, not the rule that the group type refuses agents or the 9-person cap. Those two rules come only from the comment "E0010" and the G1 canon. The check requires Buzz lines, so this fails.
- S6 PASS. `tests/test_adapters.py::test_agentverse_paths` builds a project with a dangling symlink, a link to the parent folder, and a link to a sibling folder. It refuses writes to "dangling", "up/x", "sibling/x", "../x", "/etc/passwd", and an empty path, with 0 requests sent, and allows "a/b.txt". The 14 AgentVerse tests pass. Side finding: E0044's escape is still open in this master. A direct call writing `.claude/settings.json` was accepted and sent without a hold (1 request), which lands in the engine's HOME according to E0044. The other probes (" /etc/x", "~/.bashrc", "a/../../x", and "p\n") were refused.
- S7 FAIL. I followed `vendor/spec-kit/templates/commands/analyze.md` (read-only) on specs/groups, specs/decide, and specs/settings, against `master/constitution.md`. Each task traces to a feature or contract, so that half holds. All three show the same inconsistency between spec, plan, and tasks. The spec requires every effect to pass the one gate (groups FR-008, decide FR-005, settings FR-009, and SC-002 in each). Each tasks.md has a task to "Register the actions with the assistant and the gate" (T009, T006, T010). Yet each plan's Structure Decision says the glue "imports only the contracts named above", and that list never includes `aurora_contracts.gate`, which the adapters need injected. 55 of 55 plans leave it out. Decide also cites Buzz kind 46030 (approval grant) in FR-002 and has no Buzz adapter in its plan contracts or tasks. analyze would also flag a constitution I coverage gap ("by text and by voice") as CRITICAL: no task in the three specs covers voice. Clean specs: 0 of 3. At least 2 were needed.

Passed: 2 of 7 (S2 and S6). The gate needs 6 of 7.

## Kill criteria

- Feature with no component and no outside-built AURORA service by any route: not met. The master's matrix stands at 10 covered, 30 partial, and 15 missing. Every missing row names an AURORA service and a reuse-first decision. Nothing in E0047 or the active entries shows a feature that is impossible to build from outside.
- AgentVerse cannot serve as the base: not met. The G1 canon records AgentVerse at commit 9cf7afa as Apache-2.0, running on Linux. Building from a pinned commit is required, but that does not rule it out as the base.

RESULT passed=2 total=7 killed=no
