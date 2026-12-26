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
