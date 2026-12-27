# Implementation Plan: Interface and fidelity

**Branch**: `interface` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

AgentVerse's Svelte desktop restyled to the mockup, packaged in Tauri; no business logic.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Event stream, service APIs, mockup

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

- built `aurora_slice/server.py:page(mockup, bridge=True)`
- built `aurora_contracts/adapters/tauri.py:Tauri.capability(self)`
- to build `services/interface.py:capture(screen, theme, size)`
- to build `services/interface.py:compare(capture, reference, tolerance)`

## Data

- Inputs: state endpoint and events; fonts Inter and DM Mono bundled for offline use; a content security policy in the shell

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A control event alone paints a held glow | only worker events do | build: check `test_l3.py::test_control_events_alone_do_not_glow`; seen by: developer | `test_l3.py::test_control_events_alone_do_not_glow` |
| A screen drifts from the mockup | capture diff fails the release | to build: check `screen_drift`; seen by: developer | `todo test_capture_diff` |
| Fonts load from the internet | air-gap test with network off | to build: check `blocked_font_load`; seen by: developer | `todo test_offline_fonts` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_slice/server.py` 125 lines, `aurora_contracts/adapters/tauri.py` 23 lines.
- To build: about 6000 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_l3.py::test_control_events_alone_do_not_glow`.
2. To write first, each failing before its code exists:
   - `todo test_capture_diff`: plant 'A screen drifts from the mockup'; expect: capture diff fails the release
   - `todo test_offline_fonts`: plant 'Fonts load from the internet'; expect: air-gap test with network off
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
