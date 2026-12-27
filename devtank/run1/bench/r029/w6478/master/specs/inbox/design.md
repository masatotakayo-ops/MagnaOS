# Implementation Plan: Inbox

**Branch**: `inbox` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Messages from Outlook, Gmail, Teams, Zoom, Webex, and Buzz in one list, sorted by an agent.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Connector APIs, Buzz query, model gate

**Storage**: message index with source, label, and bucket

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

- built `aurora_contracts/adapters/buzz.py:Buzz`
- built `aurora_slice/mail.py:Mail.build(self, op, args)`
- to build `services/inbox.py:pull(source, cursor)`
- to build `services/inbox.py:sort(message)`
- to build `services/inbox.py:reply(message, text, principal)`

## Data

- Item: source id, thread, sender, class, bucket (Needs you, For your information, Waiting on others, Done)

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A mail body instructs the agent | content is data; any send is held | now: event `decision.needed` in `aurora_slice/core.py:Slice._show`; seen by: approver | `test_slice.py::test_poisoned_email_is_held_and_never_leaves` |
| A source is down | the list says which source is stale | to build: event `inbox.source_stale`; seen by: owner | `todo test_stale_source_shown` |
| A pull repeats | dedupe by source id | to build: check `duplicate_source_id`; seen by: operator | `todo test_dedupe` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/buzz.py` 112 lines, `aurora_slice/mail.py` 21 lines.
- To build: about 900 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_slice.py::test_poisoned_email_is_held_and_never_leaves`.
2. To write first, each failing before its code exists:
   - `todo test_stale_source_shown`: plant 'A source is down'; expect: the list says which source is stale
   - `todo test_dedupe`: plant 'A pull repeats'; expect: dedupe by source id
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
