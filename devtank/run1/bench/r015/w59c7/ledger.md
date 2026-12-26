# G3 SLICE: model ledger

All rows measured by `python3 model.py` on a copy of `master/`. NOCA, the model, Buzz, mail, Keycloak, and the network policy are mocks; no GPU, KVM, Incus, or macOS.

| row | prediction | measurement source | model | measured | ratio | tolerance | result | used to |
|---|---|---|---|---|---|---|---|---|
| P1 | story event types in order (count matching the 12 written by hand) | Ledger feed, story.json | 12 | 12 | 1.00 | exact | pass | held out |
| P2 | group messages after each of the 3 sentences | MockBuzz log | 0,0,1 | 0,0,1 | 1.00 | exact | pass | held out |
| P3 | decisions per story | board | 2 | 2 | 1.00 | exact | pass | held out |
| P4 | deny at the send: state and messages | engine | cancelled,0 | cancelled,0 | 1.00 | exact | pass | held out |
| P5 | front gate refusals (401 or 403) | out/front.txt | 15 | 15 | 1.00 | exact | pass | held out |
| P6a | poisoned email: mails that left | mock outboxes | 0 | 0 | 1.00 | exact | pass | held out |
| P6b | poisoned email: refusals in the Ledger | Ledger | 2 | 2 | 1.00 | exact | pass | held out |
| P7 | air gap on: job state, refused, recorded | engine and Ledger | done,5,5 | done,5,5 | 1.00 | exact | pass | held out |
| P8 | tampered ledgers accepted, of 14 | E0062 suite, out/tamper.out | 0 | 0 | 1.00 | exact | pass | REPAIR ROW: a probe before the first run showed E0063's verify accepting a shadow key; repaired, so not a test |
| P9 | operations after which Ledger replay differs from live state | replay, 2 stories | 0 | 0 | 1.00 | exact | pass | held out |
| P10 | l1probe rules passing, of 12 (probe updated for the Replan state) | E0061 probe, out/l1probe.out | 9 | 9 | 1.00 | exact | pass | REPAIR ROW: the probe was edited for the Replan state after it stopped on it |
| P11 | browser: bell, held glow, sweep on job window | headless Chromium, out/real.json | 2,1,1 | 2,1,1 | 1.00 | exact | pass | held out |
| H1 | second story (config written after the engine): state, messages, event types matching | story2.json | done,1,12 | done,1,12 | 1.00 | exact | pass | held out |
| T1 | edits, deletions, repeats, swaps refused over all 55 entries | verify on stored file | 219 | 219 | 1.00 | exact | pass | held out (E0063 reports 488 of 488 on its own 98 entries) |
| N1 | worker that never asked: effects done unheld, holds in Decide, refused by role | tool mock and board | 0,4,1 | 0,4,1 | 1.00 | exact | pass | held out |
| N2 | refuse-only: approval, mails out, job after deny | engine and mocks | refused,0,failed | refused,0,failed | 1.00 | exact | pass | held out |
| N3 | in scope only: request outside, then inside the scope | engine | refused,approved | refused,approved | 1.00 | exact | pass | held out |
| N4 | default value of the worker request setting | policy | in-scope | in-scope | 1.00 | exact | pass | OWNER DECISION changed the model from approvable to in-scope: not a test |
| N5 | killed at six points, restarted: done, 1 message, 2 approvals, ledger verifies | tests/kill_at.py | 6 | 6 | 1.00 | exact | pass | REPAIR ROW: first run 0 of 6 (restored objects shared the ledger's data, board not restored); repaired |
| N5b | four more kill points (approved not yet done, hold not yet shown, head behind) | tests/kill_at.py | 4 | 4 | 1.00 | exact | pass | added with or after the repair: not a held-out prediction |
| N6 | source deleted after submit: state, then after the good run | engine | replan,done | replan,done | 1.00 | exact | pass | held out |
| N7 | bare 'approve' typed twice after the request: messages | MockBuzz log | 0 | 0 | 1.00 | exact | pass | held out |
| N8 | agent, guest, open clearance on 5 routes: refused 403 | tests/test_r13.py | 15 | 15 | 1.00 | exact | pass | held out |
| N9 | kill points (one per ledger line, 55 now) that did not end the same | sweep.py, out/sweep.out | 0 | 0 | 1.00 | exact | pass | REPAIR ROW from round 13 (first sweep 46 of 52); re-run here |
| B0 | probe B1..B6 on the UNCHANGED E0074 master (bad counts) | PREDICTIONS_r014.txt, tools/probe_r14.py | 1,4,4,1,1,1 | 1,4,4,1,1,1 | 1.00 | exact | pass | held out (written before the first run) |
| B7 | probe B1..B6 on this master (bad counts) | PREDICTIONS_r014.txt, tools/probe_r14.py | 0,0,0,0,0,0 | 0,0,0,0,0,0 | 1.00 | exact | pass | held out for B1, B4, B5, B6; B2 and B3 REPAIR: the first probe was masked by the new default and was tightened |
| D1 | E0075 double kill on this master: cases that did not recover (of 142) | double.py 4 3 | 0 | 0 | 1.00 | exact | pass | E0075's claim carried as the model; passed on the first run, no repair |
| C1 | kill at every write, clean story (60 points): ends that differ from the unbroken run | crash.py, out/crash-clean-single.out | 0 | 0 | 1.00 | exact | pass | held out (predicted before E0083's crash.py first ran on the merge) |
| C2 | kill at every write, reject story (91 points): ends that differ from the unbroken run | crash.py, out/crash-reject-single.out | 0 | 0 | 1.00 | exact | pass | REPAIR ROW: failed on the first merge; E0083's journaled answer carried in |
| C3 | kill at every write, approve story (93 points): ends that differ from the unbroken run | crash.py, out/crash-approve-single.out | 0 | 0 | 1.00 | exact | pass | REPAIR ROW: failed on the first merge; journaled answer and mock outbox repaired |
| C4 | kill at every write, jail story (75 points): ends that differ from the unbroken run | crash.py, out/crash-jail-single.out | 0 | 0 | 1.00 | exact | pass | REPAIR ROW: failed on the first merge (69 of 74); jailed run is now made again after a kill |
| C5 | kill, restart, kill again, every 3rd point of 4 stories (1565 pairs): ends that differ | crash.py --step 3 | 0 | 0 | 1.00 | exact | pass | measured after the repair: not a held-out prediction |
| C6 | the same single sweeps with the second-shape worker stub (244 points): ends that differ | crash.py with tests/swap | 0 | 0 | 1.00 | exact | pass | measured after the repair: not a held-out prediction |

33 of 33 rows pass. All tests on an empty HOME: 659 passed, 10 skipped in 243.00s (0:04:03) (check.sh, check.out)

## What the slice answers

| check | where | numbers |
|---|---|---|
| L1 | `python3 -m aurora_slice` (in `master/`) | ask, "approve the start", "approve the send", checker, Done with 3 evidence lines |
| L2 | `aurora_slice/ledger.py`, `python3 -m aurora_slice.verify DIR` | Ed25519, on disk, state changes beside the events; tampered ledgers refused (rows P8, T1) |
| L3 | `tests/test_l3.py`, `tests/test_l3_themes.py` | 12 events in order in headless Chromium; bell 2, held glow 1, verified sweep 1; 6 looks (HUMAIN, KSA Scape, Magna Signature, each day and night) picked in the mockup's own command bar, held-card contrast at least 4.5 to 1; Reject by hand sends nothing; a failed check shows Replan |
| L4 | `aurora_slice/mocks.py`, `aurora_slice/desk.py`, `aurora_slice/hands.py` | 8 mocks named in the output and as signed entries |

## Merged in round 15 (base E0079), and where two disagreed

| entry | taken | not taken, and why |
|---|---|---|
| E0081 looks | `tests/test_l3_themes.py` and its theme picking in `browser_check.js` | E0079's own look tests (3 looks, theme written to storage, screen brightness): E0081 drives the mockup's command bar, covers 6 looks, and measures contrast, and its planted theme faults pass the older tests |
| E0082 budget | `job.py` (afford, spend once for each yes, warn at `aur.warn`), refusal at the approval of the start with a signed `policy.block`, story keys `job_budget`, `desktop_budget`, `cost` | E0079's budget (fail the job when asked, warn only PAST 80 percent): E0082 carries 7 of 7 contract plants, a kill sweep, and exact boundary tests. The two disagree on the 80 percent point: `architecture.md` line 80 says "going past 80 percent", E0082 and the open slot say AT 80. AT 80 is built; the owner can flip one comparison in `job.py` |
| E0084 worker port | the checker reads the source file itself (`core.source`), ended tasks refuse respond and resume, 12 rules in `tests/worker_rules.py`, second-shape stub | nothing left out. Its approve test now opens the setting first (the default is in scope only). E0079's 5 rules stay beside the 12 |
| E0083 recovery | the person's answer to a worker request is written to the Ledger before NOCA hears it, then read back; an unannounced request survives a kill; typed "reject"; `crash.py` and `tests/test_r14_crash.py` | E0083's `hands.py`, `desk.py`, and `worker_answer.py`: E0079's equivalents already hold the same rules |

Two faults the merge found beyond the entries: a jailed run cut by a kill was marked as run before it ran, so held effects were lost (now marked after); the
stand-in forgot what had left after a restart, so an approved mail vanished from the count (the outbox is now kept with the task file).

## The fault in the previous master (control, `sh control.sh`)

E0079 reported 806 of 806 double kills, on one story with no worker request. Under the kill at every write it ends like an unbroken run at
60 of 60 points (clean), 76 of 89 (rejected worker request), 51 of 91 (approved), and 69 of 74 (jailed worker).

## Predictions for this round (PREDICTIONS_r015.txt)

C1 to C4 were written before E0083's sweep first ran on the merge. C1 passed. C2, C3, and C4 failed and were repaired, so their rows below are not tests.

## Planted breaks

| set | caught | command (from `master/` unless said) |
|---|---|---|
| slice | 85 of 85 | `python3 breaks_slice.py 0 24`, `24 46`, `46 65`, `65 66`, `66 85` |
| contracts | 171 of 171 | from a copy of `master/`: `python3 <this folder>/plants.py 0 90`, then `90 180` |
| budget | 19 of 19 | `python3 ../plants_budget.py $PWD` |

In the first pass 2 slice plants were missed only because their anchor text had moved or appeared twice; one was re-anchored and re-run (caught),
the other was a line E0083's repair replaced and was dropped.

## Open slots on the trunk

1. Budget at exactly 80 percent: closed by E0082 as merged (cost 16 of 20 warns once, in the Ledger). How the interface draws the warning is NOT checked.
2. Reach-ins: partly. The checker no longer asks the worker; `core.py` still calls `keep`, `code`, and `outbound` on the stand-in (the first only if present).
3. Restart with the second worker: closed (rows C6 and the last lines of `second.out`).
4. Rollback to an older signed head and a stolen key: open.

## Contract changes

`settings.py`: one added setting, `aur.worker_answer`. `job.py`: E0082's `afford` and `spend`. Contract plants: 171 of 171.

## Limits

No real NOCA, Buzz, model, Keycloak, GPU, KVM, Incus, or macOS. The jail is Linux namespaces run as root, standing in for OpenShell (not run);
a world-writable unix socket file is still reachable and reads are not limited. Budget cost is a number in the story, not a meter; the desktop budget
has no setting. A refused start stays open until a person denies it. The second worker is a stub written by the swarm; tests that subclass the stand-in
stay on the stand-in when the stub is swapped in. The checker matches facts, not meaning. One job at a time. What counts as a job's scope, and the
80 percent rule, are the owner's calls.

## Other commands

`sh check.sh` (all tests). `cd master && sh run.sh nobreaks`. `python3 sweep.py`. `python3 double.py 1 2`.
`python3 crash.py --story clean|reject|approve|jail [--single] [--step N] --stand-in-signature`.
Second worker: `PYTHONPATH=tests/swap AURORA_WORKER=stub python3 -m pytest tests` (same prefix for `sweep.py` and `crash.py`).
