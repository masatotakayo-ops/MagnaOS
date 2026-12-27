# Implementation Plan: Compliance

**Branch**: `compliance` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Retention, legal holds, eDiscovery export, recording consent, and audit export.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Ledger, search, artifacts, Buzz

**Storage**: policies and holds in the database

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

- built `aurora_slice/ledger.py:check_folder(folder, pub=None, state=False)`
- to build `services/compliance.py:apply_retention(now)`
- to build `services/compliance.py:hold(subject, principal)`
- to build `services/compliance.py:export(query, principal)`

## Data

- Policy: type, keep days; hold: subject, who, since

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| Retention deletes held data | hold wins | to build: event `compliance.hold_kept`; seen by: admin | `todo test_hold_beats_retention` |
| An export skips a source | export lists every source and its count | to build: event `compliance.export_partial`; seen by: admin | `todo test_export_counts` |
| Retention breaks the chain | the Ledger keeps hashes; only bodies in other stores are deleted | to build: check `ledger_verify_after_retention`; seen by: admin | `todo test_chain_survives_retention` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_slice/ledger.py` 235 lines.
- To build: about 700 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): none yet.
2. To write first, each failing before its code exists:
   - `todo test_hold_beats_retention`: plant 'Retention deletes held data'; expect: hold wins
   - `todo test_export_counts`: plant 'An export skips a source'; expect: export lists every source and its count
   - `todo test_chain_survives_retention`: plant 'Retention breaks the chain'; expect: the Ledger keeps hashes; only bodies in other stores are deleted
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
