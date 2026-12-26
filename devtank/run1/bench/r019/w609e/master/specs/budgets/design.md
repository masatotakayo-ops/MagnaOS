# Implementation Plan: Budget Economy

**Branch**: `budgets` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Money and request limits per job and desktop, on AgentVerse's spend record.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Job model, AgentVerse spend record, settings aur.warn

**Storage**: spent counters and paid refs in the Ledger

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

- built `aurora_contracts/job.py:Job.afford(self, cost, desktop=None, requests=1)`
- built `aurora_contracts/job.py:Job.spend(self, money=0.0, requests=1, desktop=None, ref=None)`
- built `aurora_slice/core.py:Slice.set_budget(self, desktop, amount, p)`
- built `aurora_slice/core.py:Slice.retry(self, job_id, p)`
- to build `services/budgets.py:read_spend(agentverse_record)`
- to build `services/budgets.py:reset_daily(now)`

## Data

- Job: budget_money, budget_requests, spent, paid refs, warn_at 0.8
- Desktop: allowance and spent by its other jobs; agent allowance is not built

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A cost is too dear | nothing runs, by any sentence | now: event `policy.block` in `aurora_slice/core.py:Slice._must_afford`; seen by: approver | `test_budget.py::test_too_dear_for_the_desktop_nothing_runs_by_any_sentence` |
| A restart charges twice | one ref is paid once | to build: event `budget.duplicate_charge_ignored`; seen by: admin | `test_budget.py::test_contract_pays_one_ref_once` |
| Two jobs spend one allowance at once | reserve under one lock before the first effect | to build: event `budget.overspent`; seen by: admin | `todo test_concurrent_reserve` |
| A person raises the budget | the stopped job continues, and the budget survives a restart | now: event `admin.action` in `aurora_slice/core.py:Slice._run_admin`; seen by: admin | `test_staging.py::test_a_budget_stop_shows_in_decide_and_only_an_admin_can_lift_it_across_a_restart` |
| A budget is changed without a yes | the gate holds it as an access change; one approval, once | now: event `decision.needed` in `aurora_slice/core.py:Slice._show`; seen by: approver | `test_staging.py::test_a_budget_stop_shows_in_decide_and_only_an_admin_can_lift_it_across_a_restart` |
| Spending passes 80 percent unseen | budget.warn is signed into the Ledger and shown on the Decide item | now: event `budget.warn` in `aurora_contracts/job.py:Job.spend`; seen by: approver | `test_staging.py::test_eighty_percent_of_a_desktop_budget_warns_in_the_ledger_and_in_decide` |

## Cost

- Running: No money is measured here: the model is a stand-in. Price per run stays 'not measured' until a real model reports tokens.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/job.py` 169 lines, `aurora_slice/core.py` 849 lines.
- To build: about 250 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_budget.py::test_too_dear_for_the_desktop_nothing_runs_by_any_sentence`, `test_budget.py::test_contract_pays_one_ref_once`, `test_staging.py::test_a_budget_stop_shows_in_decide_and_only_an_admin_can_lift_it_across_a_restart`, `test_staging.py::test_a_budget_stop_shows_in_decide_and_only_an_admin_can_lift_it_across_a_restart`, `test_staging.py::test_eighty_percent_of_a_desktop_budget_warns_in_the_ledger_and_in_decide`.
2. To write first, each failing before its code exists:
   - `todo test_concurrent_reserve`: plant 'Two jobs spend one allowance at once'; expect: reserve under one lock before the first effect
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
