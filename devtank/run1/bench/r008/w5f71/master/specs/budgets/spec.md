# Feature Specification: Budgets per job, agent, and desktop with warnings

**Feature Branch**: `026-budgets`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Budgets per job, agent, and desktop with warnings" (feature `budgets`, mockup screen `ledger`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Budgets per job, agent, and desktop with warnings on screen (Priority: P1)

A person opens the `ledger` screen and uses Budgets per job, agent, and desktop with warnings.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `ledger` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Budgets per job, agent, and desktop with warnings, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Budgets per job, agent, and desktop with warnings without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Budgets per job, agent, and desktop with warnings, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Budgets per job, agent, and desktop with warnings is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Budgets per job, agent, and desktop with warnings: Budgets per job, agent, and desktop with warnings.
- **FR-002**: System MUST deliver Budgets per job, agent, and desktop with warnings through this interface from the gap matrix: GET and PUT `/api/agents/budgets`, state. Checked: GET,PUT `/api/agents/budgets` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:239`; POST `/api/usage/record` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:200`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. Missing: per job, per agent, per desktop.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Budgets per job, agent, and desktop with warnings has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Budgets per job, agent, and desktop with warnings happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: AgentVerse budgets + AURORA Budget service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
