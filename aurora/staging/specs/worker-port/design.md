# Implementation Plan: Worker port

**Branch**: `worker-port` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

One door to any screen worker, so NOCA or the stand-in can be swapped with no core change.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: NOCA, OpenShell, Linux namespaces

**Storage**: worker task files; AURORA keeps the record

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

NOCA sandboxes are stand-ins through G5.

## Interfaces

- built `aurora_slice/workers.py:Port`
- built `aurora_slice/hands.py:jailed(code)`
- built `aurora_slice/hands.py:request(s, task, line)`
- built `aurora_contracts/adapters/noca.py:NocaBridge.pull(self)`
- built `aurora_contracts/adapters/noca.py:NocaBridge.decide(self, item_id, approver, decision=None, answer=None)`
- to build `services/workers.py:Port.openshell_policy(self, task)`

## Data

- Task: job id, query, mode; events: step, approval request, question, verdict

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A worker acts before asking | conformance rules fail it | build: check `test_worker_port.py::test_broken_worker_is_caught`; seen by: developer | `test_worker_port.py::test_broken_worker_is_caught` |
| No sandbox can be made | no worker runs | now: refusal `aurora_slice/hands.py:run`; seen by: caller | `test_hands.py::test_no_sandbox_no_worker` |
| A world open socket file on the host | still reachable, a known limit | to build: check `host_world_writable_sockets`; seen by: operator | `test_hands.py::test_limit_a_world_open_socket_file_is_still_reachable` |
| Real OpenShell egress is open | deny all but the port | to build: check `sandbox_egress_open`; seen by: operator | `todo test_openshell_egress_deny` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_slice/workers.py` 36 lines, `aurora_slice/hands.py` 72 lines, `aurora_contracts/adapters/noca.py` 195 lines.
- To build: about 200 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_worker_port.py::test_broken_worker_is_caught`, `test_hands.py::test_no_sandbox_no_worker`, `test_hands.py::test_limit_a_world_open_socket_file_is_still_reachable`.
2. To write first, each failing before its code exists:
   - `todo test_openshell_egress_deny`: plant 'Real OpenShell egress is open'; expect: deny all but the port
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
