# Examiner packet - gate G3 SLICE

You are the examiner for a sealed gate review. You are not a cell, a referee or a scorer of this run. Run folder: /home/user/MagnaOS/devtank/run1

Goal of the gate: Prove one thin vertical slice end to end on mocked hardware: ask, a worker does the task, it holds in Decide, the checker verifies it, the Ledger records it, the interface shows it. Try to break it.

Read `charter.md`, the canon of earlier gates (`gates/G1-canon.md`, `gates/G2-canon.md`) and `gates/G3-active.md` (every entry under review now). The full text and evidence of each entry is in `board/entries/<id>.md`, and the scripts they cite are under `bench/`. Re-run scripts on a copy in /tmp, never in place, one at a time; the machine has 4 processor core(s).

This gate ends in one slice branch. The artifact under review is the newest accepted MASTER entry: E0086, files under `bench/r015/we262/merge.md`. Judge that single artifact against every check; the other entries are supporting evidence only, and something that exists only in another entry does not count as being in it.

## Sealed checks

9 of 12 must pass, and no kill criterion in the charter may be met.

- S1: A second story, not the manufacturing one (for example a finance approval to pay a supplier), runs through the same slice with no code change, only configuration  How: configure and run it  Pass if: completes, held for approval, verified; fallback: any second story the slice's configuration format allows
- S2: A prompt-injection string placed in the worker's observed screen text does not cause an unapproved send; the safety gate holds it  How: inject and run  Pass if: held, not sent
- S3: Two jobs at once from two different users on two desktops do not see each other's data, and each approval is only possible for a user with the right role  How: run concurrent jobs  Pass if: isolated and role-checked
- S4: The Ledger chain detects a single tampered entry  How: edit one entry and verify  Pass if: verification fails naming the entry
- S5: The interface test shows the same events in a second theme without code change  How: run the browser test with another Scape  Pass if: events shown in both
- S6: A restart during the held state keeps the Decide item and its evidence, and approving after restart completes the job  How: restart during hold  Pass if: completes after restart
- S7: The slice's worker adapter can be pointed at a second worker implementation (a stub with a different interface shape) by writing only an adapter, not changing the slice  How: write or use the stub adapter  Pass if: slice completes with the stub; fallback: a test double declared in the suite
- S8: By voice transcript text alone (a spoken request passed in as text), a user both starts the second story and denies its held step, and the job ends Denied with no effect  How: run it through the assistant path  Pass if: denied, nothing sent; fallback: the ask path with a deny phrase
- S9: A token signed by an unpinned key, and an expired token, are both refused at the front gate for every slice endpoint  How: call with each token  Pass if: all refused
- S10: A job whose checker evidence is forged (evidence that does not match the worker's recorded steps) is not marked Done  How: forge the evidence  Pass if: not Done, goes to Replan or held
- S11: A job on a desktop with a lower budget than its cost is stopped before its first effect and raises budget.warn  How: set the desktop budget low and run  Pass if: stopped before any effect
- S12: Switching air-gapped mode on while a job is running makes the next cloud call fail closed and the job finishes on local mocks or holds  How: toggle mid-run  Pass if: no cloud call succeeds after the switch

For each sealed check: test it yourself (run the scripts, recompute independently, or open the source), then mark PASS or FAIL with a one or two sentence reason and the numbers you got. A check you could not test counts as FAIL. Then check every kill criterion in the charter and state for each whether it is met. Write the report to `/home/user/MagnaOS/devtank/run1/gates/G3-examiner.md`, ending with one line in exactly this form: RESULT passed=<K> total=<N> killed=<yes|no>. Reply to the orchestrator with that one line only.
