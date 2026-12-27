# Implementation Plan: OpenShell

**Branch**: `openshell` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Sandbox lifecycle over the gateway's gRPC service.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the OpenShell public interface, pinned

**Storage**: gateway state

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Gateway not run here.

## Interfaces

- built `aurora_contracts/adapters/openshell.py:OpenShell.build(self, op, args)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/openshell.py:OpenShell.policy(self, task)`

## Data

- Ops: create, list, exec, stop, delete

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A command runs without a yes | exec is an outside write and is held | now: refusal `aurora_contracts/gate.py:Gate.pass_through`; seen by: caller | `test_adapters.py::test_openshell` |
| A sandbox is left running after a job ends | sweep stops it | to build: event `sandbox.orphan`; seen by: operator | `todo test_sandbox_sweep` |
| Policy allows outside network | deny all but the AURORA port | to build: check `sandbox_egress_open`; seen by: operator | `todo test_egress_deny` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/openshell.py` 17 lines, `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 250 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_openshell`.
2. To write first, each failing before its code exists:
   - `todo test_sandbox_sweep`: plant 'A sandbox is left running after a job ends'; expect: sweep stops it
   - `todo test_egress_deny`: plant 'Policy allows outside network'; expect: deny all but the AURORA port
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
