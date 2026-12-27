# Implementation Plan: Event contract and stream

**Branch**: `events` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

A closed catalog of events; the interface plays them.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Ledger, server stream

**Storage**: data/events.json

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

- built `aurora_contracts/events.py:check_payload(event_type, data)`
- built `aurora_contracts/events.py:plays(event_type, quiet=False)`
- built `aurora_slice/server.py:make(port=0, story=None, folder=None)`
- to build `services/events.py:stream(principal, since)`

## Data

- Catalog entry: type, sound, visual, source, required and typed fields

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| An unknown event or field | refused | now: refusal `aurora_contracts/events.py:check_payload`; seen by: caller | `test_events.py::test_closed_catalog_and_required_fields` |
| Quiet hours hide a decision | decision.needed still plays | to build: check `decision_unplayed`; seen by: approver | `test_events.py::test_quiet_hours` |
| A viewer receives events of another desktop | filter by permission before sending | to build: check `stream_cross_desktop`; seen by: admin | `todo test_stream_filtered` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/events.py` 96 lines, `aurora_slice/server.py` 119 lines.
- To build: about 150 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_events.py::test_closed_catalog_and_required_fields`, `test_events.py::test_quiet_hours`.
2. To write first, each failing before its code exists:
   - `todo test_stream_filtered`: plant 'A viewer receives events of another desktop'; expect: filter by permission before sending
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
