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
| T1 | edits, deletions, repeats, swaps refused over all 52 entries | verify on stored file | 207 | 207 | 1.00 | exact | pass | held out (E0063 reports 488 of 488 on its own 98 entries) |
| N1 | worker that never asked: effects done unheld, holds in Decide, refused by role | tool mock and board | 0,4,1 | 0,4,1 | 1.00 | exact | pass | held out |
| N2 | refuse-only: approval, mails out, job after deny | engine and mocks | refused,0,failed | refused,0,failed | 1.00 | exact | pass | held out |
| N3 | in scope only: request outside, then inside the scope | engine | refused,approved | refused,approved | 1.00 | exact | pass | held out |
| N4 | default value of the worker request setting | policy | approvable | approvable | 1.00 | exact | pass | held out |
| N5 | killed at six points, restarted: done, 1 message, 2 approvals, ledger verifies | tests/kill_at.py | 6 | 6 | 1.00 | exact | pass | REPAIR ROW: first run 0 of 6 (restored objects shared the ledger's data, board not restored); repaired |
| N5b | four more kill points (approved not yet done, hold not yet shown, head behind) | tests/kill_at.py | 4 | 4 | 1.00 | exact | pass | added with or after the repair: not a held-out prediction |
| N6 | source deleted after submit: state, then after the good run | engine | replan,done | replan,done | 1.00 | exact | pass | held out |
| N7 | bare 'approve' typed twice after the request: messages | MockBuzz log | 0 | 0 | 1.00 | exact | pass | held out |
| N8 | agent, guest, open clearance on 5 routes: refused 403 | tests/test_r13.py | 15 | 15 | 1.00 | exact | pass | held out |
| N9 | killed after each of the first run's ledger lines, restarted: ends the same | sweep.py, out/sweep.out | 52 of 52 | 52 of 52 | 1.00 | exact | pass | REPAIR ROW: not predicted before; first sweep 46 of 52 (start-up cut short was refused); repaired |

24 of 24 rows pass. All tests on an empty HOME: 516 passed, 10 skipped in 86.64s (0:01:26)

## What the slice answers

| check | where | numbers |
|---|---|---|
| L1 | `python3 -m aurora_slice` (in `master/`) | ask, "approve the start", "approve the send", checker, Done with 3 evidence lines |
| L2 | `aurora_slice/ledger.py`, `python3 -m aurora_slice.verify DIR` | Ed25519, on disk, state changes beside the events; 52 entries in story one |
| L3 | `tests/test_l3.py` | 12 events in order in Chromium; bell 2, held glow 1, verified sweep 1; a failed check shows Replan |
| L4 | `aurora_slice/mocks.py`, `aurora_slice/desk.py` (MockHands) | 6 mocks named in the output and as signed entries, plus the mock tool hands |

## Merged this round (base E0067), and where two disagreed

E0068 to E0072 were built on E0065, not on E0067, so each was compared by topic.

| entry | taken | not taken, and why |
|---|---|---|
| E0068 poisoned email | AURORA words the title of a worker's request | Its Decide path: E0067 already shows worker requests (held twice, 0 mails) |
| E0069 typed sentences | An approval names its action: a bare "yes" releases nothing. E0067 and E0069 disagreed; E0069 wins on its measurement (0 messages against 1) | Its story files and disk group: E0067 already runs two stories from config |
| E0070 air gap | Loading native code (ctypes) is refused too | Its airgap.py: E0067's fence already refuses UDP and spawn (E0066's escapes). Its fallback to a local model is NOT merged: this master has no model routing. Carried, not re-run: E0070's story also completed with only loopback |
| E0071 front gate | Agents are refused, and every route needs internal clearance (state shows message bodies). E0067 let an agent, a guest, or an open-cleared caller read | Its server: E0067 already has a front gate. Carried: 144 refusals on E0064's server |
| E0072 refuse-only | The value "refuse-only": no approval, and a deny stops the worker and fails the job | As the only behaviour: E0068 and E0067 let the person approve. The owner has not decided, so it is one setting with "approvable" as default |

## Open slots, closed on mocks

1. The gate checks effects without being asked: a worker's tools exist only as adapter operations (`desk.py`, mail). A stand-in that never asks gets 0 effects: send, delete, pay, and outside write are held; grant is refused by role; an in-project write runs.
2. Worker requests: `workspace.worker_requests` = approvable (default), refuse-only, or in scope only (every call is a send to an address in the story's `scope`, default the job's group). Set by sentence, owner or admin only. It is a slice setting, not yet one of the 92 in the contracts catalog.
3. Restart: `restore.py` rebuilds jobs, Decide items, and gate holds from the signed Ledger. 52 of 52 kill points after a ledger line, plus chosen points inside the send, end done with 1 message and 2 approvals.
4. Replan: new job state `replan` in `aurora_contracts/job.py` (a contract change: a failed check no longer returns to running). The interface shows it; "run it again" asks for a new start.

## Contract changes

`job.py`: state `replan` and verb `retry`. `tools/l1probe.py`, `tests/test_job.py`, and two slice tests expect it. Contract plants rerun after the change: 171 of 171 caught (`out/plants_a.out`, `out/plants_b.out`).

## Limits

No real NOCA, Buzz, model, Keycloak, GPU, KVM, Incus, or macOS. A real worker process can act outside AURORA's adapters: OpenShell or a firewall must deny it (not run here). After a crash, a tool effect whose outcome cannot be read back is recorded as unknown and not repeated (not tested by a kill). A retried worker run cut short may run twice (a run only drafts). A half-written ledger line, rollback to an older signed head, and theft of the key file stop or escape recovery: the first is refused, the other two are not detected. Kills are process exits, not power loss. Ledger state entries hold message text. The checker matches facts, not meaning. One job at a time. l1probe's 3 gaps remain inside `aurora_contracts` alone.

## Other commands

`cd master && sh run.sh` (add `nobreaks` to skip the planted breaks). `python3 sweep.py` (the kill sweep). `python3 breaks_slice.py` (58 of 58 caught). Tests with the pinned clones: 520 passed, 6 skipped (`out/tests_clones.out`).
