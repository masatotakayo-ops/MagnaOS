# Implementation Plan: LiveKit

**Branch**: `livekit` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Meetings and huddles over the RoomService API.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the LiveKit public interface, pinned

**Storage**: LiveKit server; recordings in project storage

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

- built `aurora_contracts/adapters/livekit.py:LiveKit.validate(self, op, args)`
- built `aurora_contracts/adapters/livekit.py:LiveKit.build(self, op, args)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- built `aurora_slice/meeting.py:agent_token(key, secret, agent, desktop, room, life=600, now=None)`
- to build `services/livekit.py:person_token(principal, room)`
- to build `services/livekit.py:record(room, consent)`

## Data

- Ops: start_meeting, who_is_there, remove, send_note, set_permission, end_meeting

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A hidden agent listens | refused | to build: event `meeting.hidden_refused`; seen by: admin | `todo test_hidden_participant_refused` |
| An uncleared person joins a classified room | place labels apply | now: refusal `aurora_contracts/gate.py:Gate.pass_through`; seen by: caller | `test_adapters.py::test_meetings_use_the_same_places` |
| Recording starts without consent | blocked until every join has seen the notice | to build: event `record.blocked`; seen by: caller | `todo test_consent_before_record` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/livekit.py` 24 lines, `aurora_contracts/adapters/base.py` 92 lines, `aurora_slice/meeting.py` 21 lines.
- To build: about 700 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_meetings_use_the_same_places`.
2. To write first, each failing before its code exists:
   - `todo test_hidden_participant_refused`: plant 'A hidden agent listens'; expect: refused
   - `todo test_consent_before_record`: plant 'Recording starts without consent'; expect: blocked until every join has seen the notice
3. Live: An agent joins livekit-server v1.14.1 with its own token (deploy/smoke.sh); media is not sent.
