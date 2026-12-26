# Examiner packet - gate G2 CONTRACTS

You are the examiner for a sealed gate review. You are not a cell, a referee or a scorer of this run. Run folder: /home/user/MagnaOS/devtank/run1

Goal of the gate: Write the contracts as code with tests: the job model, the event contract, the settings schema, the permission model and one adapter interface per adopted component. A contract without a test that can fail does not count.

Read `charter.md`, the canon of earlier gates (`gates/G1-canon.md`) and `gates/G2-active.md` (every entry under review now). The full text and evidence of each entry is in `board/entries/<id>.md`, and the scripts they cite are under `bench/`. Re-run scripts on a copy in /tmp, never in place, one at a time; the machine has 4 processor core(s).

This gate ends in one contracts branch. The artifact under review is the newest accepted MASTER entry: E0047, files under `bench/r008/w7e85/model.py`. Judge that single artifact against every check; the other entries are supporting evidence only, and something that exists only in another entry does not count as being in it.

## Sealed checks

6 of 7 must pass, and no kill criterion in the charter may be met.

- S1: A test shows an event emitted by a mock NOCA worker (an approval request) becomes worker.held and a Decide item through the adapter, and approving it resumes the job  How: run the test  Pass if: the test exists and passes; fallback: a mock emitter in the test suite
- S2: The job model rejects marking a job Done without evidence from the checker, in a test  How: run the job tests  Pass if: rejected
- S3: A Guest cannot read a classified group's messages and an agent without clearance cannot write a confidential artifact into an open group, both in tests  How: run the permission tests  Pass if: both refused
- S4: A settings change made by asking (a natural-language request routed to the settings contract) is recorded with its source as Ask in history and can be undone, in a test  How: run the settings tests  Pass if: recorded and undone
- S5: The Buzz adapter maps an AURORA group with an agent member onto a Buzz channel type that accepts agents, honouring the 9-person direct message cap, in a test against Buzz source facts  How: run the adapter test  Pass if: the test passes and cites the Buzz lines
- S6: The dangling-symlink write escape found in G1 is blocked by the file adapter in a test  How: run the test  Pass if: the write outside the project folder is refused
- S7: Every spec's tasks.md lists only tasks traceable to a contract or a feature; Spec Kit's analyze run over three specs chosen by the examiner reports no contradiction between spec, plan, and tasks  How: follow vendor/spec-kit/templates/commands/analyze.md on three specs  Pass if: no contradiction in at least two of three

For each sealed check: test it yourself (run the scripts, recompute independently, or open the source), then mark PASS or FAIL with a one or two sentence reason and the numbers you got. A check you could not test counts as FAIL. Then check every kill criterion in the charter and state for each whether it is met. Write the report to `/home/user/MagnaOS/devtank/run1/gates/G2-examiner.md`, ending with one line in exactly this form: RESULT passed=<K> total=<N> killed=<yes|no>. Reply to the orchestrator with that one line only.
