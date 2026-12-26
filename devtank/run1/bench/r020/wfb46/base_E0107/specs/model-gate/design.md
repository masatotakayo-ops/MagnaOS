# Implementation Plan: Model gate

**Branch**: `model-gate` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

The one way to a model. The model is one setting: stand-in here, Ollama on the Mac, server models later.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Ollama or vLLM, AgentVerse llm capability, classification labels

**Storage**: request record per job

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

- built `aurora_slice/model.py:Model.generate(self, p, desktop, prompt, data_class='internal')`
- built `aurora_slice/core.py:Slice.cloud_model(self, url, prompt)`
- built `aurora_slice/egress.py:fence(on, refused)`
- to build `services/model_gate.py:complete(prompt, job, data_class)`
- to build `services/model_gate.py:choose(desktop_setting, data_class)`

## Data

- Record: job, model, local or cloud, tokens, data class; keys stay in the gate

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| Classified text is sent to a cloud model | refused by data class | now: refusal `aurora_slice/model.py:Model.generate`; seen by: caller | `test_staging.py::test_a_cloud_model_gets_no_classified_data_and_nothing_while_air_gapped` |
| Air-gapped and a cloud call is tried | refused and recorded | now: event `admin.action` in `aurora_slice/core.py:Slice.fenced`; seen by: admin | `test_slice.py::test_air_gapped_story_completes_and_outside_calls_are_refused_and_recorded` |
| The model is down | the job waits and says so; no silent cloud fallback | now: health `model`; seen by: operator | `todo test_no_cloud_fallback` |

## Cost

- Running: About 57 tokens per second for a 9B model on the owner's Mac (charter Mac results).
- Already written (shared files are counted in each design that uses them): `aurora_slice/model.py` 26 lines, `aurora_slice/core.py` 806 lines, `aurora_slice/egress.py` 54 lines.
- To build: about 250 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_staging.py::test_a_cloud_model_gets_no_classified_data_and_nothing_while_air_gapped`, `test_slice.py::test_air_gapped_story_completes_and_outside_calls_are_refused_and_recorded`.
2. To write first, each failing before its code exists:
   - `todo test_no_cloud_fallback`: plant 'The model is down'; expect: the job waits and says so; no silent cloud fallback
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
