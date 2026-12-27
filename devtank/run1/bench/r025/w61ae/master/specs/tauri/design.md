# Implementation Plan: Tauri

**Branch**: `tauri` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Desktop shell with the least permissions.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the Tauri public interface, pinned

**Storage**: none

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

No violation of the constitution to justify.

## Interfaces

- built `aurora_contracts/adapters/tauri.py:Tauri.capability(self)`
- built `aurora_contracts/adapters/tauri.py:Tauri.build(self, op, args)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/tauri.py:shell_config(server_url)`

## Data

- Commands: title, show, hide, focus, emit; capability file lists only these

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| The webview gets shell or file access | capability test fails | build: check `test_adapters.py::test_tauri_shell_is_least_privilege`; seen by: developer | `test_adapters.py::test_tauri_shell_is_least_privilege` |
| Page content loads from outside | content security policy | to build: event `shell.csp_violation`; seen by: operator | `todo test_csp_blocks_remote` |
| An old shell talks to a new server | version check at connect | to build: refusal `shell.version_old`; seen by: caller | `todo test_version_check` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/tauri.py` 23 lines, `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 200 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_tauri_shell_is_least_privilege`.
2. To write first, each failing before its code exists:
   - `todo test_csp_blocks_remote`: plant 'Page content loads from outside'; expect: content security policy
   - `todo test_version_check`: plant 'An old shell talks to a new server'; expect: version check at connect
3. Live: The shell builds and shows the mockup on the owner's Mac (charter).
