# Tasks: Workflows and routines by schedule, webhook, or event

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/flows/` and import `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_flows.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_flows_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_flows.py`
- [ ] T005 [US1] Implement Workflows and routines by schedule, webhook, or event in `aurora/services/flows/`
- [ ] T006 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_flows_ask.py`
- [ ] T007 [US2] Register the actions of Workflows and routines by schedule, webhook, or event with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
