# Implementation Plan: Calendar

**Branch**: `calendar` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Two way sync with Outlook and Google; Find a time across people and agents.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Microsoft Graph, Google Calendar API, LiveKit

**Storage**: events with source id and etag

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Cloud accounts: not run here.

## Interfaces

- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/calendar.py:sync(source, token)`
- to build `services/calendar.py:find_time(people, length, window)`
- to build `services/calendar.py:book(slot, principal)`

## Data

- Event: source id, etag, start, end, time zone, attendees, class

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| Both sides changed one event | newer etag wins and the loser is kept in the Ledger | to build: event `calendar.conflict`; seen by: owner | `todo test_sync_conflict` |
| A booking sends invites | held as a send | to build: event `decision.needed`; seen by: approver | `todo test_booking_held` |
| Daylight saving shifts a slot | stored with time zone | to build: check `slot_timezone_mismatch`; seen by: operator | `todo test_dst_slot` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 800 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): none yet.
2. To write first, each failing before its code exists:
   - `todo test_sync_conflict`: plant 'Both sides changed one event'; expect: newer etag wins and the loser is kept in the Ledger
   - `todo test_booking_held`: plant 'A booking sends invites'; expect: held as a send
   - `todo test_dst_slot`: plant 'Daylight saving shifts a slot'; expect: stored with time zone
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
