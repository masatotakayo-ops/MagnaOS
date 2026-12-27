# Implementation Plan: LiveKit agents

**Branch**: `livekit-agents` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Agents that attend meetings, take notes, and answer.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the LiveKit agents public interface, pinned

**Storage**: notes saved as artifacts

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Speech quality needs a GPU: not run here.

## Interfaces

- built `aurora_contracts/adapters/livekit_agents.py:check_packages(names)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/livekit_agents.py:NoteTaker.join(self, room)`
- to build `services/livekit_agents.py:NoteTaker.finish(self)`

## Data

- Package list is checked; the local inference package is never installed

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| The blocked package is installed | build fails | build: check `test_adapters.py::test_livekit_agents_blocked_package`; seen by: developer | `test_adapters.py::test_livekit_agents_blocked_package` |
| Speech models are not on the server | the agent joins as text only and says so | to build: event `meeting.text_only`; seen by: caller | `todo test_no_speech_model` |
| An agent acts on spoken words | effects go through the gate and Decide | to build: event `decision.needed`; seen by: approver | `todo test_spoken_send_held` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/livekit_agents.py` 10 lines, `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 800 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_livekit_agents_blocked_package`.
2. To write first, each failing before its code exists:
   - `todo test_no_speech_model`: plant 'Speech models are not on the server'; expect: the agent joins as text only and says so
   - `todo test_spoken_send_held`: plant 'An agent acts on spoken words'; expect: effects go through the gate and Decide
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
