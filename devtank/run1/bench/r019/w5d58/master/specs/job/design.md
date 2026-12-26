# Implementation Plan: Job model

**Branch**: `job` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

The one unit of work. State changes are events; only the checker closes a job.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Work Ledger, permissions

**Storage**: Ledger events; rebuilt on restart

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

- built `aurora_contracts/job.py:Job`
- built `aurora_contracts/job.py:Job.step(self, agent, label, total)`
- built `aurora_contracts/job.py:Job.hold(self, agent, effect, kind='send')`
- built `aurora_contracts/job.py:Job.check(self, checker, ok, evidence, verified_steps=())`
- built `aurora_contracts/job.py:Job.cancel(self, who)`
- built `aurora_slice/restore.py:job(state, jid, ledger)`
- to build `services/jobs.py:JobStore.of_desktop(self, desktop)`
- to build `services/jobs.py:Runner.run_all(self, desktops)`

## Data

- Job: id, asked_by, desktop, project, agents, engines, budget, trust, state, steps, evidence, result, paid refs
- States: queued, running, held, verifying, replan, done, failed, cancelled; the closed table is job.MOVES

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A caller marks a job done without evidence | refused; only check() reaches done | now: refusal `aurora_contracts/job.py:Job.check`; seen by: caller | `test_job.py::test_no_shortcut_to_done` |
| A kill between two writes | replay from the Ledger ends as the unbroken run | now: event `admin.action` in `aurora_slice/core.py:Slice._restore`; seen by: admin | `test_r14_crash.py::test_a_kill_at_any_write_ends_the_same` |
| Two desktops run jobs at once | each job is locked on its own; one Ledger writer | to build: check `ledger_writer_conflict`; seen by: operator | `todo test_concurrent_desktops` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/job.py` 169 lines, `aurora_slice/restore.py` 40 lines.
- To build: about 250 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_job.py::test_no_shortcut_to_done`, `test_r14_crash.py::test_a_kill_at_any_write_ends_the_same`.
2. To write first, each failing before its code exists:
   - `todo test_concurrent_desktops`: plant 'Two desktops run jobs at once'; expect: each job is locked on its own; one Ledger writer
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
