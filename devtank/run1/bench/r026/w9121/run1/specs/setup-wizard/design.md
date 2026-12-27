# Implementation Plan: First-run wizard

**Branch**: `setup-wizard` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

One wizard, 15 steps for a company and 14 for one person; each step can be skipped, resumed, or asked.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Settings service, Keycloak, AgentVerse first boot

**Storage**: step state in settings; setup.done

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

- built `aurora_contracts/settings.py:Settings.set(self, key, p, value, desktop=None, src='settings')`
- to build `services/wizard.py:steps(path)`
- to build `services/wizard.py:apply(step, answers, principal)`
- to build `services/wizard.py:resume(state)`

## Data

- Step: id, path, answers, done or skipped

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A step dies half way | rerun is safe, writes are idempotent | to build: event `setup.step_resumed`; seen by: admin | `todo test_resume_half_step` |
| A stranger reaches the wizard first | one time boot code printed on the server | to build: event `setup.code_refused`; seen by: owner | `todo test_boot_code_required` |
| A model file fails its fingerprint | step blocked | to build: refusal `setup.bad_fingerprint`; seen by: caller | `todo test_fingerprint_mismatch` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/settings.py` 212 lines.
- To build: about 700 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): none yet.
2. To write first, each failing before its code exists:
   - `todo test_resume_half_step`: plant 'A step dies half way'; expect: rerun is safe, writes are idempotent
   - `todo test_boot_code_required`: plant 'A stranger reaches the wizard first'; expect: one time boot code printed on the server
   - `todo test_fingerprint_mismatch`: plant 'A model file fails its fingerprint'; expect: step blocked
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
