# Implementation Plan: Freefall

**Branch**: `freefall` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

The user's own computer, one visible step per gate decision.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the Freefall public interface, pinned

**Storage**: none

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Desktop control: not run here.

## Interfaces

- built `aurora_contracts/adapters/freefall.py:Freefall.validate(self, op, args)`
- built `aurora_contracts/adapters/freefall.py:Freefall.build(self, op, args)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/freefall.py:DeviceBridge.pair(self, device, principal)`
- to build `services/freefall.py:DeviceBridge.send(self, step)`

## Data

- Ops: observe, tasks, act, stop; run_task and set_mode are left out on purpose

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| Two steps hide in one line | refused | now: refusal `aurora_contracts/adapters/freefall.py:Freefall.validate`; seen by: caller | `test_adapters.py::test_freefall_one_visible_step` |
| Hover says block | blocked | now: refusal `aurora_contracts/gate.py:Gate.pass_through`; seen by: caller | `test_adapters.py::test_screen_can_block_a_desktop_step` |
| The laptop drops off mid step | the job holds; no blind retry | to build: event `device.lost`; seen by: owner | `todo test_device_offline_holds` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/freefall.py` 29 lines, `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 500 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_freefall_one_visible_step`, `test_adapters.py::test_screen_can_block_a_desktop_step`.
2. To write first, each failing before its code exists:
   - `todo test_device_offline_holds`: plant 'The laptop drops off mid step'; expect: the job holds; no blind retry
3. Live: An AURORA device service on the laptop connects out to the server (E0024).
