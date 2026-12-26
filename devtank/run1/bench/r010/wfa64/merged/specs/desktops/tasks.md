# Tasks: Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/desktops/` and import `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_desktops.py`
- [ ] T003 [US1] Implement Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows: Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows in `aurora/services/desktops/`
- [ ] T004 [US1] Close the gap. No grouping of projects, apps, agents, and windows.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_desktops_ask.py`
- [ ] T006 [US2] Register the actions of Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
