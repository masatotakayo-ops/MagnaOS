# Tasks: Work Ledger and spend ledger

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/ledger/` and import `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_ledger.py`
- [ ] T003 [US1] Implement Work Ledger and spend ledger: Work Ledger and spend ledger in `aurora/services/ledger/`
- [ ] T004 [US1] Close the gap. Missing: the job-step ledger.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_ledger_ask.py`
- [ ] T006 [US2] Register the actions of Work Ledger and spend ledger with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
