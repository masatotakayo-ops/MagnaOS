# Examiner packet - gate G4 DESIGN

You are the examiner for a sealed gate review. You are not a cell, a referee or a scorer of this run. Run folder: /home/user/MagnaOS/devtank/run1

Goal of the gate: Turn the proven slice into a complete design per service: interfaces, data, failure modes, cost, and the test plan for the build.

Read `charter.md`, the canon of earlier gates (`gates/G1-canon.md`, `gates/G2-canon.md`, `gates/G3-canon.md`) and `gates/G4-active.md` (every entry under review now). The full text and evidence of each entry is in `board/entries/<id>.md`, and the scripts they cite are under `bench/`. Re-run scripts on a copy in /tmp, never in place, one at a time; the machine has 4 processor core(s).

This gate ends in one design document. The artifact under review is the newest accepted MASTER entry: E0105, files under `bench/r018/wec74/master/DESIGN.md`. Judge that single artifact against every check; the other entries are supporting evidence only, and something that exists only in another entry does not count as being in it.

## Sealed checks

6 of 8 must pass, and no kill criterion in the charter may be met.

- S1: A design document chosen by the examiner (for example Decide or the operability layer) has failure modes that match what the code actually does when the examiner triggers one of them  How: trigger the failure  Pass if: behaviour matches the design; fallback: the design for the Ledger
- S2: The compose stack comes up from a clean Docker state with one command and every health check turns healthy within ten minutes  How: docker compose down -v, then up  Pass if: all healthy
- S3: A Keycloak user in a group mapped to the Finance desktop can approve a Finance job, and a Plant-only user cannot, through the running stack  How: create users in Keycloak and try  Pass if: role rules hold through real tokens
- S4: A message from an agent in a Buzz group is signed by that agent's own key and the Work Ledger records it  How: post through the stack and verify  Pass if: signature and Ledger entry present
- S5: An agent joins a LiveKit room as a named participant and its join is recorded as meeting.join in the event stream  How: run the agent join  Pass if: join recorded; fallback: a signalling-only join if media cannot run here
- S6: Three jobs on three desktops at once, including one held, all finish correctly with no cross-desktop data and no duplicate effect  How: run them concurrently  Pass if: all correct
- S7: A budget warning appears in Decide with the numbers, and raising the budget lets the stopped job continue without restarting it  How: run the budget flow  Pass if: continues after the raise
- S8: Killing the Buzz relay mid-job makes the job hold, not fail or duplicate, and it resumes when Buzz is back  How: stop and start the Buzz container  Pass if: held then resumed

For each sealed check: test it yourself (run the scripts, recompute independently, or open the source), then mark PASS or FAIL with a one or two sentence reason and the numbers you got. A check you could not test counts as FAIL. Then check every kill criterion in the charter and state for each whether it is met. Write the report to `/home/user/MagnaOS/devtank/run1/gates/G4-examiner.md`, ending with one line in exactly this form: RESULT passed=<K> total=<N> killed=<yes|no>. Reply to the orchestrator with that one line only.
