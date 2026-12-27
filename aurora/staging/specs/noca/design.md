# Implementation Plan: NOCA

**Branch**: `noca` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Screen worker driven by its command line; its events become AURORA events.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the NOCA public interface, pinned

**Storage**: NOCA's task files

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Sealed desktops need KVM and a GPU: not run here.

## Interfaces

- built `aurora_contracts/adapters/noca.py:Noca.validate(self, op, args)`
- built `aurora_contracts/adapters/noca.py:Noca.build(self, op, args)`
- built `aurora_contracts/adapters/noca.py:NocaBridge.pull(self)`
- built `aurora_contracts/adapters/noca.py:NocaBridge.decide(self, item_id, approver, decision=None, answer=None)`
- built `aurora_contracts/adapters/noca.py:NocaBridge.resume(self, approver)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/noca.py:Noca.install_services(self)`

## Data

- Ops: run, status, events, pause, stop, respond, answer, resume; --approve-tools is never passed

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| NOCA pauses before tool calls, not effects | the whole run is held, and the jail holds unasked effects | now: refusal `aurora_contracts/adapters/base.py:Adapter.call`; seen by: caller | `test_adapters.py::test_noca_never_approves_all_tools` |
| A failed resume is reported as running | reported as it is | now: refusal `aurora_contracts/adapters/noca.py:NocaBridge.decide`; seen by: caller | `test_adapters.py::test_noca_refusal_and_failed_resume_are_not_reported_as_running` |
| A new NOCA version changes a command | its own parser must accept ours | build: check `test_drift.py::test_nocas_own_parser_accepts_every_command_we_build`; seen by: developer | `test_drift.py::test_nocas_own_parser_accepts_every_command_we_build` |
| GPL archives end up in our package | fetched at install only | to build: check `package_licence_scan`; seen by: developer | `todo test_package_has_no_gpl` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/noca.py` 195 lines, `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 250 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_noca_never_approves_all_tools`, `test_adapters.py::test_noca_refusal_and_failed_resume_are_not_reported_as_running`, `test_drift.py::test_nocas_own_parser_accepts_every_command_we_build`.
2. To write first, each failing before its code exists:
   - `todo test_package_has_no_gpl`: plant 'GPL archives end up in our package'; expect: fetched at install only
3. Live: Run a real NOCA worker on the server inside OpenShell.
