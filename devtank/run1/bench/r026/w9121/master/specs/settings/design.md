# Implementation Plan: Settings service

**Branch**: `settings` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

One place for every setting, written through to the part that owns it, with undo.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Keycloak, Buzz, LiveKit, AgentVerse, Tauri interfaces

**Storage**: locks and AURORA values; other values stay in their owner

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

- built `aurora_contracts/settings.py:Settings.get(self, key, p, desktop=None)`
- built `aurora_contracts/settings.py:Settings.set(self, key, p, value, desktop=None, src='settings')`
- built `aurora_contracts/settings.py:Settings.lock(self, key, p, value, desktop=None)`
- built `aurora_contracts/settings.py:Settings.undo(self, n, p, src='settings')`
- built `aurora_contracts/settings.py:Settings.admit(self, key, p, value, desktop=None, src='settings', policy=False)`
- to build `services/settings.py:register_app_manifest(manifest)`
- to build `services/settings.py:writer_for(owner)`

## Data

- Catalog: data/settings.json (key, type, choices, scope, owner, default, lock); 8 of 92 held by adopted parts today (E0021)

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A write to the owning part fails | nothing changes | to build: event `setting.write_failed`; seen by: admin | `test_settings.py::test_a_failed_write_changes_nothing` |
| Someone turns the gate off | fixed value | now: refusal `aurora_contracts/settings.py:Settings.admit`; seen by: caller | `test_settings.py::test_the_safety_gate_cannot_be_turned_off` |
| Undo after a later change | refused | now: refusal `aurora_contracts/settings.py:Settings.undoable`; seen by: caller | `test_settings.py::test_undo_refuses_when_changed_since` |
| The owning part changes a value behind AURORA | read from the owner, no copy kept | now: refusal `aurora_contracts/settings.py:Settings.get`; seen by: caller | `test_settings.py::test_get_reads_the_owning_part_and_keeps_no_copy` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/settings.py` 212 lines.
- To build: about 500 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_settings.py::test_a_failed_write_changes_nothing`, `test_settings.py::test_the_safety_gate_cannot_be_turned_off`, `test_settings.py::test_undo_refuses_when_changed_since`, `test_settings.py::test_get_reads_the_owning_part_and_keeps_no_copy`.
2. To write first, each failing before its code exists:
   - none
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
