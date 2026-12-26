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
