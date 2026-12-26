# Tasks: Workspace named after the company, renamable live

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/workspace/` and import `aurora_contracts.settings`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.settings`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front` is broken, in `tests/contract/test_workspace.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_workspace_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_workspace.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/workspace.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Workspace named after the company, renamable live in `aurora/services/workspace/`
- [ ] T007 [US1] Test that fails while this gap is open. In AgentVerse 'workspace' means a project container, not the company.
- [ ] T008 [US1] Close the gap. In AgentVerse 'workspace' means a project container, not the company.
- [ ] T009 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_workspace_ask.py`
- [ ] T010 [US2] Register the actions of Workspace named after the company, renamable live with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
