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
| P10 | l1probe rules passing, of 12 | E0061 probe, out/l1probe.out | 9 | 9 | 1.00 | exact | pass | held out |
| P11 | browser: bell, held glow, sweep on job window | headless Chromium, out/real.json | 2,1,1 | 2,1,1 | 1.00 | exact | pass | held out |
| H1 | second story (config written after the engine): state, messages, event types matching | story2.json | done,1,12 | done,1,12 | 1.00 | exact | pass | held out |
| T1 | edits, deletions, repeats, swaps refused over all 47 entries | verify on stored file | 187 | 187 | 1.00 | exact | pass | held out (E0063 reports 488 of 488 on its own 98 entries) |

14 of 14 rows pass. All tests on an empty HOME: 484 passed, 10 skipped in 64.31s (0:01:04)

## What the slice answers

| check | where | numbers |
|---|---|---|
| L1 | `python3 -m aurora_slice` (in `master/`) | ask, approve the start, approve the send, checker, Done with 3 evidence lines; by three typed sentences |
| L2 | `aurora_slice/ledger.py`, `python3 -m aurora_slice.verify DIR` | Ed25519, on disk, real clock time, state changes beside the events; 47 entries in story one |
| L3 | `tests/test_l3.py` | 12 events in order in Chromium; bell 2, held glow 1, verified sweep 1 on the job window |
| L4 | `aurora_slice/mocks.py` | 6 mocks, named in the output and as signed Ledger entries |

## Merged entries, and where two disagreed

| topic | kept | dropped | why |
|---|---|---|---|
| Who sends | E0065: the worker drafts, AURORA sends the approved bytes | E0064 and E0063 path: approve the worker's own send | On the NocaBridge path an approval binds NOCA's request id only; a mock worker shows one text and sends another (test `test_limit_a_worker_tool_approval_binds_the_request_id_not_the_bytes`) |
| Event at verifying | E0061: `worker.done` on submit, checker and evidence rules in `job.py` | E0064: `worker.done` emitted by hand after `verify.pass` | With E0061 the Ledger replays the verifying state; 2 older event lists gain `worker.done` |
| Starting the worker | E0065: the `noca.run` hold shows in Decide (2 approvals) | E0064: `run` never called (1 approval) | The adapter holds every run (E0008). Whether asking also approves the start is still the owner's open decision |
| Ledger and keys | E0063: Ed25519 Work Ledger with state records | E0065 and E0064: HMAC keys; E0062 reference verifier with a shared secret file | Verifying needs only the public key |
| Verify command | E0063, repaired | E0063 as submitted | E0062's suite found it accepts a line with the `actor` key written twice (1 of 14); now 0 of 14 |
| Failed call | E0061 finding, repaired in `adapters/base.py` | | A second `admin.action` "<op> failed" entry is written |
| Browser | E0064 bridge and controls | | Without a job window the same events give no glow and the sweep falls to the top bar; 2 demo pop-ups are switched off in the served copy |

E0066 was rejected and is not merged. The two escapes its referee found (UDP sendto, os.spawnv) are refused and tested here.

## Open slots of this gate

1. Front gate on every endpoint: closed (15 of 15 refusals, signed-in story completes).
2. Instruction inside read content: closed on mocks (held twice, 0 mails leave). The gate holds it but does not judge it: a person who approves sends it (control test).
3. Air-gapped mode: closed on mocks (Done; 5 of 5 outside attempts refused and recorded). The fence is a Python audit hook; native code and other processes are not covered.
4. Story in configuration, start and approve by typed sentences: closed (2 configs, no code change). The request sentence and the approve words are a closed grammar, not a model.

## Carried numbers not re-run here

E0063: 8 operations changed state with no Ledger entry on events alone, with real NOCA (stub model). E0064: 8 of 8 browser tests. E0065: 14 of 14 planted breaks. E0061: the G2 master passed 2 of 12 probe rules. This slice has not run real NOCA or real Buzz.

## Limits

l1probe's 3 remaining gaps are inside `aurora_contracts` alone: nothing there makes a Job from a request, and a raw gate hold emits no decision event. `aurora_slice` does both (tests `test_ask_to_done_by_sentences_only`, `test_any_gate_hold_shows_in_decide`). Jobs are not restored after a restart. Rollback to an older signed head and theft of the key file are not detected. Ledger state entries hold message text. The checker matches facts, not meaning. One job at a time.

## Other commands

Tests with the pinned bench clones (`AURORA_CLONES=...`): 488 passed, 6 skipped (`out/tests_clones.out`).

`cd master && sh run.sh` (story, second story, air gap, verify, tamper suite, probe, all tests, 32 planted breaks; about 4 minutes). Slice breaks: 32 of 32 caught (`out/breaks_slice.out`). Contract plants after the `job.py` and `base.py` repairs: 171 of 171 caught (`out/plants_a.out`, `out/plants_b.out`; `python3 ../plants.py 0 90`, then `90 171`, from a copy of `master`).
