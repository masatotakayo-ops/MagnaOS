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
| M-reject | E0083: kill points not ending as the unbroken run, story reject | crash.py --single --witness | 0 | 0 | 1.00 | exact | pass | REPAIR ROW: E0079 lost 13 of 89 here (control.out) and did not read 'reject' |
| M-approve | E0083: kill points not ending as the unbroken run, story approve | crash.py --single --witness | 0 | 0 | 1.00 | exact | pass | REPAIR ROW: E0079 lost 40 of 91; the stand-in's outbox is now kept on disk |
| M-jail | E0083: kill points not ending as the unbroken run, story jail | crash.py --single --witness | 0 | 0 | 1.00 | exact | pass | REPAIR ROW: E0079 lost 5 of 74; a killed jailed run is now run again |
| M-look | E0081: looks (2 Scapes and Signature, day and night) that react and read | tests/test_l3_themes.py | 6 passed | 6 passed | 1.00 | exact | pass | held out (passed at the first merge run) |
| M-warn | slot 1: warning at exactly 80 percent in Ledger and browser, none below | tests/test_l3_budget.py | 2 passed | 2 passed | 1.00 | exact | pass | REPAIR ROW: first run failed (the bridge called a function out of its reach) |
| M-port | E0084: 12 port rules on 2 shapes | tests/test_worker_port.py -k conforms | 24 passed | 24 passed | 1.00 | exact | pass | REPAIR ROW: W8 failed once after the outbox change |
| S2 | slot 2: stand-in deleted: core.py hashes that differ, stories Done | tools/no_standin.py | 1,2 | 1,2 | 1.00 | exact | pass | held out (first run) |
| S3 | slot 3: ticket worker, single and double kills not ending the same | tools/no_standin.py double | 0 | 0 | 1.00 | exact | pass | held out (first run) |
| S4 | slot 4: rollback points accepted by the ledger alone, refused with the witness | tests/test_witness.py | 54,54 | 54,54 | 1.00 | exact | pass | held out (first run) |

36 of 36 rows pass. All tests on an empty HOME: 695 passed, 10 skipped in 318.50s (0:05:18) (from final.out: sh t.sh final.out)

# MASTER G3 SLICE (cell c002, round 15): E0079 plus E0081, E0082, E0084, and E0083's recovery

Code: `master/` (complete). One command from an empty copy: `cd master && sh run.sh` (`quick` skips tests and breaks, under 3 minutes here).
Python 3 with pytest, node with Playwright, root on Linux for the jail. All tests: `sh t.sh` (695 passed, 10 skipped).

## What the slice answers

| check | where | numbers |
|---|---|---|
| L1 | `python3 -m aurora_slice` | ask, "approve the start", "approve the send", checker, Done; a second story and an air-gapped run end the same way |
| L2 | `ledger.py`, `verify.py`, `witness.py` | Ed25519 entries on disk; 55 in story one; 0 of 14 tampered ledgers accepted; with a witness, 54 of 54 rollback points refused |
| L3 | `tests/test_l3.py`, `test_l3_themes.py`, `test_l3_budget.py` | 12 events in order; bell, held glow, verified sweep; 6 looks readable (2 Scapes and Signature, day and night); warning banner at 80 percent; Reject and Replan |
| L4 | `mocks.py`, `ticket_worker.py`, `hands.py`, `witness.py` | 8 mocks named in the output and as signed entries, under the name of the worker that ran; the witness is also a mock |

## Merged, and where entries disagreed

| entry | taken | not taken, and why |
|---|---|---|
| E0081 looks | Its six-look browser test and contrast and painted-effect checks | E0079's three-look test and its brightness check, and its second way of picking a theme: E0081 covers 6 looks against 3 and reads contrast 4.5 to 1 |
| E0082 budget | The job contract (`afford`, pay once per yes, warn at `aur.warn`), refusal when the start is approved, signed `policy.block` | E0079's refusal at ask time, which failed the job and warned only past 80: E0082 has kill sweeps and 7 contract plants. E0079's story key `budget` still works as the desktop budget |
| E0084 worker port | 12 rules on 2 shapes, the checker reads the source file itself, ended tasks refuse | Nothing dropped. E0079's 5 slice rules with a ticket worker stay beside them |
| E0083 recovery | The worker answer is in the Ledger before NOCA hears it; a request made but not announced survives a restart; typed "reject"; the stand-in keeps its outbox on disk | Its jail protocol and port, which refuses a raw "send": E0079's `hands.py` holds it in Decide instead, and has its own 14 tests. One E0083 test was changed to match |

## The one warning rule (slot 1, closed)

Warn when a job or its desktop has used **aur.warn percent or more** of its budget (default 80). The mockup's setting reads "Send a warning
when a work order uses this much of its budget"; `architecture.md` line 80 says "going past 80 percent". The setting is the more exact text
and is what the person sets, so 80 itself warns. The signed `budget.warn` comes before `worker.started`; the interface shows the banner
"Budget at 80 percent" and a card in Decide. 95.9 of 120 credits warns nothing. Test: `tests/test_l3_budget.py`.
The job budget is 120 (the story's `job_budget`): `aur.budget` is held by AgentVerse in the settings split and is not connected here.

## Stand-in deleted (slot 2, closed)

`core.py` reaches a worker only through `workers.Port`. `tools/no_standin.py` deletes the class `MockNoca` from a copy, plugs in the
ticket-queue worker with `AURORA_WORKER_FACTORY=aurora_slice.ticket_worker:make`, prints the same `core.py` hash for both runs, and runs the
story, the poisoned email, and the kill sweeps. `Slice.noca_mock` remains as a door for tests only.

## Restart with the second worker (slot 3, closed)

Ticket worker, stand-in deleted: single kills 60 of 60 (clean), 91 of 91 (reject), 93 of 93 (approve) end as the unbroken run; double kills
217 of 217 (clean) and 501 of 501 (reject, every 3rd point) do too. No second send, no question asked or answered twice. The jailed story
is run only with the stand-in (75 of 75), because the ticket worker runs no code.

## Rollback and a stolen key (slot 4, closed on a mock)

`witness.py` keeps (count, head) outside the slice's folder, signed with a second key, moving only forward. Set `AURORA_WITNESS=DIR`; check
with `python3 -m aurora_slice.verify DIR --witness WDIR`. Across one story the ledger alone accepts 54 of 54 older signed heads; with the
witness 54 of 54 are refused, as are a re-signed history and two invented entries, and the slice will not start on a rolled-back ledger.
Kill sweeps with the witness on: 60, 91, 93, and 75 points, all end as the unbroken run.
Limits: one invented entry past the witness passes (the allowance for a kill between ledger and witness); the witness here is a file under
the same user, so it protects only when it runs on another machine or account; it is off unless `AURORA_WITNESS` is set.

## Found by this merge

- E0079 lost 13 of 89 kill points when a person rejected a worker's request, 40 of 91 when one was approved, and 5 of 74 in the jailed
  story (`sh control.sh`). After the repair: 0 of 91, 0 of 93, 0 of 75.
- A jailed run killed half way was marked as run and never run again, so held effects were lost. It is now marked after it ends.
- With the second-shape stub swapped in for the whole suite (`tests/swap`), 26 tests fail (668 pass, `swap.out`, one test fewer than now):
  most set or read the stand-in's own fields (`test_worker_answer.py`). E0084's "same count with either worker" no longer holds for the
  merged suite. The port rules and the slice runs with each worker do pass.

## Proof counts

695 passed, 10 skipped (`final.out`). Slice plants 109 of 109 caught (`breaks_*.out`, run in chunks while tests were still being added; one
plant that only moved a safe re-run was dropped as equivalent). Contract plants 171 of 171 (`contract_plants.out`). Model: `ledger.md`.

## Limits

No real NOCA, OpenShell, Buzz, model, Keycloak, GPU, KVM, Incus, or macOS. The jail is Linux namespaces run as root. A world-writable unix
socket file is still reachable and reads are not limited. Budget cost is a number in the story, not a meter. A refused start stays open
until a person rejects it. The checker matches facts, not meaning. One job at a time. Owner still to decide: what a job's scope is, the
warning point if "past 80" was meant, and where the witness runs.
