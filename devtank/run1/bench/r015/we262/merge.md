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
