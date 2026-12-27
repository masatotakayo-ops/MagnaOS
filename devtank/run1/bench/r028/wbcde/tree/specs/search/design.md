# Implementation Plan: Search

**Branch**: `search` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

One index that returns only what the asker is cleared to see.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Buzz search, Postgres full text (postgres:17 in staging)

**Storage**: index rows with class and desktop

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

- built `aurora_contracts/permissions.py:cleared(p, data_class)`
- built `aurora_contracts/permissions.py:enter(p, desktop, place)`
- to build `services/search.py:index(item)`
- to build `services/search.py:query(text, principal)`

## Data

- Row: kind, ref, desktop, class, text, updated

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A hit leaks through snippet or count | filter before ranking and counting | to build: check `search_uncleared_hit`; seen by: admin | `todo test_no_leak_in_counts` |
| Deleted data stays indexed | delete events remove rows | to build: check `index_orphan_rows`; seen by: operator | `todo test_delete_reaches_index` |
| A class is raised after indexing | row updated on the event | to build: check `index_label_mismatch`; seen by: admin | `todo test_reclass_reindexes` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/permissions.py` 161 lines.
- To build: about 500 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): none yet.
2. To write first, each failing before its code exists:
   - `todo test_no_leak_in_counts`: plant 'A hit leaks through snippet or count'; expect: filter before ranking and counting
   - `todo test_delete_reaches_index`: plant 'Deleted data stays indexed'; expect: delete events remove rows
   - `todo test_reclass_reindexes`: plant 'A class is raised after indexing'; expect: row updated on the event
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
