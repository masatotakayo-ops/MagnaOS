# Feature Specification: Ask AURORA: one conversation that answers with evidence and acts

**Feature Branch**: `001-ask`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Ask AURORA: one conversation that answers with evidence and acts" (feature `ask`, mockup screen `aurora`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Ask AURORA on screen (Priority: P1)

A person opens the `aurora` screen and uses Ask AURORA.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `aurora` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use one conversation that answers with evidence and acts, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Ask AURORA without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for one conversation that answers with evidence and acts, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Ask AURORA is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Ask AURORA: one conversation that answers with evidence and acts.
- **FR-002**: System MUST deliver Ask AURORA through this interface from the gap matrix: POST session prompt; POST `/agents/api/chat`. Checked: POST session prompt (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:171`; POST `/agents/api/chats/{id}/messages` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:146`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. Missing: one Ask conversation across the workspace with evidence and actions.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Ask AURORA has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Ask AURORA happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: AgentVerse + AURORA Ask service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
