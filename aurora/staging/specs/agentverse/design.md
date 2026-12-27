# Implementation Plan: AgentVerse

**Branch**: `agentverse` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Base platform through cloudd's HTTP API, behind the front gate.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the AgentVerse public interface, pinned

**Storage**: AgentVerse's own store

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Incus projects are stand-ins until the server move.

## Interfaces

- built `aurora_contracts/adapters/agentverse.py:AgentVerse.validate(self, op, args)`
- built `aurora_contracts/adapters/agentverse.py:AgentVerse.build(self, op, args)`
- built `aurora_contracts/adapters/agentverse.py:safe_path(root, rel)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/agentverse.py:build_from_pinned_commit()`

## Data

- Ops: list_projects, delete_project, grant, read_file, write_file, prompt, answer_permission; HTTP routes in AgentVerse.HTTP

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| cloudd has no authorization | only the front reaches it | now: refusal `aurora_contracts/adapters/base.py:Adapter.call`; seen by: caller | `test_front.py::test_no_caller_is_refused_before_cloudd` |
| A standing permission skips the gate | never accepted | now: refusal `aurora_contracts/adapters/base.py:Adapter.call`; seen by: caller | `test_adapters.py::test_agentverse_never_grants_a_standing_permission` |
| cloudd changes a route | drift test against pinned routes | build: check `test_drift.py::test_mock_routes_still_match_cloudd`; seen by: developer | `test_drift.py::test_mock_routes_still_match_cloudd` |
| Someone reaches cloudd's port directly | it sits on a network only the front joins | to build: check `cloudd_port_reachable`; seen by: operator | `todo test_cloudd_not_published` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/agentverse.py` 71 lines, `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 300 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_front.py::test_no_caller_is_refused_before_cloudd`, `test_adapters.py::test_agentverse_never_grants_a_standing_permission`, `test_drift.py::test_mock_routes_still_match_cloudd`.
2. To write first, each failing before its code exists:
   - `todo test_cloudd_not_published`: plant 'Someone reaches cloudd's port directly'; expect: it sits on a network only the front joins
3. Live: Build cloudd from the pinned commit and run the route suite against it.
