# Feature Specification: Six engines plus the company's own model

**Feature Branch**: `015-engines`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Six engines plus the company's own model" (feature `engines`, mockup screen `engines`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Six engines plus the company's own model on screen (Priority: P1)

A person opens the `engines` screen and uses Six engines plus the company's own model.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `engines` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Six engines plus the company's own model, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Six engines plus the company's own model without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Six engines plus the company's own model, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Six engines plus the company's own model is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Six engines plus the company's own model: Six engines plus the company's own model.
- **FR-002**: System MUST deliver Six engines plus the company's own model through this interface from the gap matrix: Engine table; GET project engines. Checked: GET `/api/projects/{name}/engines` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:192`; GET `/api/llm/routes` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:196`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. Missing: the company model as a seventh engine and the AURORA engine.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Six engines plus the company's own model has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Six engines plus the company's own model happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: AgentVerse agentd + AURORA engine.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
