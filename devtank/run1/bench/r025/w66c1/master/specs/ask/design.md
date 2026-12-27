# Implementation Plan: Ask and assistant

**Branch**: `ask` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

One place to ask; every screen action has a sentence.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Engines, job model, settings, adapters

**Storage**: none of its own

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

- built `aurora_contracts/ask.py:intent(text)`
- built `aurora_contracts/ask.py:Ask.request(self, text, p, desktop=None)`
- built `aurora_contracts/ask.py:Ask.undo(self, p)`
- built `aurora_slice/core.py:Slice.ask(self, text, p, desktop=None)`
- built `aurora_slice/core.py:Slice.say(self, text, p, desktop=None)`
- built `aurora_slice/answer.py:question(text)`
- built `aurora_slice/answer.py:begin(app, text, p, desktop, model)`
- built `aurora_slice/answer.py:end(app, job, reply, error=None)`
- to build `services/ask.py:route(text, principal, engines)`
- to build `services/ask.py:catalog_phrases(adapters, cards)`

## Data

- Intent: verb, object, value; unknown text becomes a model request, never an action
- Answer job: a sentence that starts with no command word; its answer is data and is never read as a command

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| The model does not report a finished answer | the job fails with the reason | now: event `admin.action` in `aurora_slice/answer.py:note`; seen by: caller | `test_ask_answer.py::test_without_the_models_done_report_nothing_is_answered` |
| An unclear request | changes nothing | now: refusal `aurora_contracts/ask.py:Ask.request`; seen by: caller | `test_ask.py::test_unclear_or_forbidden_requests_change_nothing` |
| A multi change request half fails | rolled back | now: refusal `aurora_contracts/ask.py:Ask.request`; seen by: caller | `test_ask.py::test_a_write_that_fails_midway_is_rolled_back` |
| A model invents an operation | closed operation list per adapter | now: refusal `aurora_contracts/adapters/base.py:Adapter.call`; seen by: caller | `todo test_model_output_closed_list` |

## Cost

- Running: ask_intent under 0.01 ms for the fixed sentences; model routing not measured.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/ask.py` 70 lines, `aurora_slice/core.py` 879 lines, `aurora_slice/answer.py` 105 lines.
- To build: about 600 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_ask_answer.py::test_without_the_models_done_report_nothing_is_answered`, `test_ask.py::test_unclear_or_forbidden_requests_change_nothing`, `test_ask.py::test_a_write_that_fails_midway_is_rolled_back`.
2. To write first, each failing before its code exists:
   - `todo test_model_output_closed_list`: plant 'A model invents an operation'; expect: closed operation list per adapter
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
