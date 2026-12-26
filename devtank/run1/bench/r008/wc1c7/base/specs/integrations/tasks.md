# Tasks: Teams, Zoom, and Webex connectors

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/integrations/` and import `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.permissions`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.permissions` is broken, in `tests/contract/test_integrations.py`
- [ ] T003 [US1] Implement Teams, Zoom, and Webex connectors: Teams, Zoom, and Webex connectors in `aurora/services/integrations/`
- [ ] T004 [US1] Close the gap. No connector in any base component.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_integrations_ask.py`
- [ ] T006 [US2] Register the actions of Teams, Zoom, and Webex connectors with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
