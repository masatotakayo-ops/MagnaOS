# Implementation Plan: Cisco Webex connector

**Branch**: `webex` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

AURORA complements Cisco Webex through official interfaces.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: messages, meetings, recordings, and transcripts APIs, a bot, and an embedded app

**Storage**: cursors, tokens in Passwords and Access

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Vendor cloud and app approval: not run here; build against a mock first.

## Interfaces

- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/webex.py:connect(admin_consent)`
- to build `services/webex.py:pull(cursor)`
- to build `services/webex.py:post(chat, text, principal)`
- to build `services/webex.py:join_as_note_taker(meeting)`

## Data

- Mirrored item: source id, chat or meeting, sender, time, class

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| Consent or token is revoked | connector pauses and tells the admin | to build: event `connector.paused`; seen by: admin | `todo test_webex_revoked` |
| A post leaves the company | held as a send | to build: event `decision.needed`; seen by: approver | `todo test_webex_post_held` |
| Rate limit | back off and keep the cursor | to build: event `connector.rate_limited`; seen by: operator | `todo test_webex_rate_limit` |
| Air-gapped | connector paused | to build: event `connector.paused`; seen by: admin | `todo test_webex_airgap_paused` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 1100 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): none yet.
2. To write first, each failing before its code exists:
   - `todo test_webex_revoked`: plant 'Consent or token is revoked'; expect: connector pauses and tells the admin
   - `todo test_webex_post_held`: plant 'A post leaves the company'; expect: held as a send
   - `todo test_webex_rate_limit`: plant 'Rate limit'; expect: back off and keep the cursor
   - `todo test_webex_airgap_paused`: plant 'Air-gapped'; expect: connector paused
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
