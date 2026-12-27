# Implementation Plan: Teach by showing

**Branch**: `teach` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Records a task, makes a routine, and replays it sealed before it may run.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Freefall buttons, worker screen, AgentVerse routines

**Storage**: recording steps, then a routine

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Screen capture on a laptop: not run here.

## Interfaces

- built `aurora_slice/workers.py:Port`
- to build `services/teach.py:record(session)`
- to build `services/teach.py:to_routine(steps)`
- to build `services/teach.py:replay_check(routine)`

## Data

- Step: button pressed, screen crop, target; password fields are never read

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A password is typed while recording | field is skipped | to build: event `record.discard`; seen by: caller | `todo test_password_never_recorded` |
| Replay passes on the wrong target | checker reads the source, not the worker | to build: event `verify.fail`; seen by: owner | `todo test_replay_checker_reads_source` |
| An unchecked routine is scheduled | refused | to build: refusal `teach.unchecked`; seen by: caller | `todo test_unchecked_refused` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_slice/workers.py` 36 lines.
- To build: about 700 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): none yet.
2. To write first, each failing before its code exists:
   - `todo test_password_never_recorded`: plant 'A password is typed while recording'; expect: field is skipped
   - `todo test_replay_checker_reads_source`: plant 'Replay passes on the wrong target'; expect: checker reads the source, not the worker
   - `todo test_unchecked_refused`: plant 'An unchecked routine is scheduled'; expect: refused
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
