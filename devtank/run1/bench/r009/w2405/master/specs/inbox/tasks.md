# Tasks: Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz)

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/inbox/` and import `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.adapters.buzz`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.adapters.buzz`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_inbox.py`
- [ ] T003 [US1] Implement Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz): Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz) in `aurora/services/inbox/`
- [ ] T004 [US1] Close the gap. No Outlook, Gmail, Teams, Zoom, or Webex client.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_inbox_ask.py`
- [ ] T006 [US2] Register the actions of Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz) with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
