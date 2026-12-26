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

27 of 27 rows pass. All tests on an empty HOME: 585 passed, 10 skipped in 166.49s (0:02:46)

## What the slice answers

| check | where | numbers |
|---|---|---|
| L1 | `python3 -m aurora_slice` (in `master/`) | ask, "approve the start", "approve the send", checker, Done with 3 evidence lines |
| L2 | `aurora_slice/ledger.py`, `python3 -m aurora_slice.verify DIR` | Ed25519, on disk, state changes beside the events; 55 ledger entries in story one |
| L3 | `tests/test_l3.py` | 12 events in order in headless Chromium; bell 2, held glow 1, verified sweep 1; the same in Signature dark, Signature light, and the KSA Scape; Reject by hand sends nothing; a failed check shows Replan |
| L4 | `aurora_slice/mocks.py`, `aurora_slice/desk.py`, `aurora_slice/hands.py` | 8 mocks named in the output and as signed entries |

## Merged this round (base E0074), and where two disagreed

| entry | taken | not taken, and why |
|---|---|---|
| E0073 Replan | Its safe checker: an empty or blank facts list is not a pass, and a group that cannot be read is a failed check. E0074 alone closed an empty list as Done (probe B1) | Its replan moves and offer: E0074's "run it again" is rebuilt from the Ledger after a kill, E0073's offer is a function held in memory |
| E0075 recovery | Its double-kill sweep, run against E0074's own restore.py (`double.py`): 806 of 806 recover at step 1 and 2 | Its restore.py: E0074 and E0075 each wrote one; E0074's passed E0075's stronger test, so it stays. E0075's figure of 2331 cases is on its own code and is not claimed here |
| E0077 jailed worker | The jail and the one port (`hands.py`). Held effects now go through the master's own Decide items, so they survive a restart (E0077 listed that as a limit) | Its own hold closure and its `Hands` adapter: `desk.py` already is that adapter |
| E0078 worker setting | The setting `aur.worker_answer` in the settings catalog, the same rule where the NOCA token is used, and exact scope matching (tool and every argument) | E0074's slice-only setting and its scope (a send to a listed address, any body): E0078's is stricter and was checked against the request shape real NOCA prints. E0078's default "approvable": the owner chose in scope only |
| E0072 stop on refusal | Kept only for refuse-only | In scope only: a deny is a plain no and the job goes on (E0068: the poisoned email story still ends Done) |

## Owner's decision as built

Default `aur.worker_answer` = in-scope. `worker_scope` in the story lists the exact calls a person may approve; it is empty by default, so
every worker request or unasked effect can only be rejected until it is listed or an admin picks "approvable". A person can reject any
Decide item by hand: a Reject button on every card, or "deny" typed.

## Open slots on the trunk

1. ONE JOB (this merge): closed on mocks.
2. Interface test in dark, light, and a second Scape: closed (`tests/test_l3.py`), with a screenshot brightness check that light and dark differ by more than 60 of 255.
3. Worker conformance: closed (`tests/test_conformance.py`): 5 rules, the stand-in and a ticket-queue stub with other verbs behind a 40-line adapter, `core.py` unchanged by the swap, and a control worker that acts first fails a rule.
4. Budget: closed (`tests/test_budget.py`): cost over what the desktop has left fails the job before the start is even asked. The warning stays PAST 80 percent, as `architecture.md` line 80 and the contract say; the slot's wording "at 80 percent" differs and was not followed.

## Found by this merge

On E0074 a cancelled job, or a job whose send was denied, still released 4 of 4 held effects (probe B2, B3). `_drop_dead` closes it. The first
version of that probe and two tests passed for the wrong reason (the new scope default refused first); the planted break that removed the
sweep survived, and both were tightened. With the sweep removed the probe again reads 4 of 4 (`probe_control.out`).

## Contract changes

`settings.py`: one added setting, `aur.worker_answer`; `tests/test_settings.py` counts 92 plus 1. `job.py` is unchanged from E0074. Contract plants: 171 of 171.

## Limits

No real NOCA, Buzz, model, Keycloak, GPU, KVM, Incus, or macOS. The jail is Linux namespaces run as root, standing in for OpenShell (not run);
a world-writable unix socket file is still reachable and reads are not limited (tested limits from E0077). Restart is not run with the
ticket stub. Budget cost is a number in the story, not a meter. The conformance rules cover one job and one request. A story changed after
the job was asked is refused on restart. The checker matches facts, not meaning. One job at a time.

## Other commands

`sh check.sh` (all tests). `cd master && sh run.sh nobreaks`. `python3 sweep.py`. `python3 double.py 1 2` (806 of 806, about 3 minutes).
`python3 breaks_slice.py 0 36`, `36 54`, `54 71` (71 of 71, each under 5 minutes). `python3 ../plants.py 0 90` and `90 171` from a copy of master.
