# Implementation Plan: Skyfall

**Branch**: `skyfall` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Offline Mac agent through its nine MCP tools.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the Skyfall public interface, pinned

**Storage**: none

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Needs Apple silicon and macOS 27: not run here; the Mac was on 26.3.

## Interfaces

- built `aurora_contracts/adapters/skyfall.py:Skyfall.validate(self, op, args)`
- built `aurora_contracts/adapters/skyfall.py:Skyfall.build(self, op, args)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/skyfall.py:check_platform(info)`

## Data

- Ops: look, screenshot, click, type, press, scroll, drag, open, stop; look and screenshot are reads

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| Tool names drift | list is checked against the app's source | build: check `test_adapters.py::test_skyfall_tools_match_the_app`; seen by: developer | `test_adapters.py::test_skyfall_tools_match_the_app` |
| open gets an app and a URL | refused | now: refusal `aurora_contracts/adapters/base.py:Adapter.call`; seen by: caller | `todo test_open_one_target` |
| The Mac runs an older macOS | say so at pairing; fall back to Freefall | to build: refusal `skyfall.old_macos`; seen by: caller | `todo test_old_macos_refused` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/skyfall.py` 22 lines, `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 250 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_skyfall_tools_match_the_app`.
2. To write first, each failing before its code exists:
   - `todo test_open_one_target`: plant 'open gets an app and a URL'; expect: refused
   - `todo test_old_macos_refused`: plant 'The Mac runs an older macOS'; expect: say so at pairing; fall back to Freefall
3. Live: Rerun on the Mac after it moves to macOS 27.
