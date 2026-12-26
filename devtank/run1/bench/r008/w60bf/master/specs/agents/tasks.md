# Tasks: Agents as members: chat, mention, categories

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/agents/` and import `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.buzz`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.buzz`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_agents.py`
- [ ] T003 [US1] Implement Agents as members: chat in `aurora/services/agents/`
- [ ] T004 [US1] Implement Agents as members: mention in `aurora/services/agents/`
- [ ] T005 [US1] Implement Agents as members: categories in `aurora/services/agents/`
- [ ] T006 [US1] Close the gap. Missing: bridge to agentd engines, categories.
- [ ] T007 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_agents_ask.py`
- [ ] T008 [US2] Register the actions of Agents as members with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
