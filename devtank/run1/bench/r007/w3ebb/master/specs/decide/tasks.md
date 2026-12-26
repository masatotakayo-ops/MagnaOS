# Tasks: Decide: one approval queue with evidence and undo

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/decide/` and import `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.noca`, `aurora_contracts.adapters.openshell`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.noca`, `aurora_contracts.adapters.openshell` is broken, in `tests/contract/test_decide.py`
- [ ] T003 [US1] Implement Decide: one approval queue with evidence and undo in `aurora/services/decide/`
- [ ] T004 [US1] Close the gap. Missing: one queue across AgentVerse, NOCA, and OpenShell, evidence, and undo.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_decide_ask.py`
- [ ] T006 [US2] Register the actions of Decide with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
