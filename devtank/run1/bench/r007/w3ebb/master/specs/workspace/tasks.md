# Tasks: Workspace named after the company, renamable live

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/workspace/` and import `aurora_contracts.settings`, `aurora_contracts.events`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.settings`, `aurora_contracts.events` is broken, in `tests/contract/test_workspace.py`
- [ ] T003 [US1] Implement Workspace named after the company, renamable live: Workspace named after the company, renamable live in `aurora/services/workspace/`
- [ ] T004 [US1] Close the gap. In AgentVerse 'workspace' means a project container, not the company.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_workspace_ask.py`
- [ ] T006 [US2] Register the actions of Workspace named after the company, renamable live with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
