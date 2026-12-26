# Feature Specification: Terminal in project tools

**Feature Branch**: `013-terminal`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Terminal in project tools" (feature `terminal`, mockup screen `terminal`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Terminal in project tools on screen (Priority: P1)

A person opens the `terminal` screen and uses Terminal in project tools.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `terminal` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Terminal in project tools, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Terminal in project tools without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Terminal in project tools, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Terminal in project tools is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Terminal in project tools: Terminal in project tools.
- **FR-002**: System MUST deliver Terminal in project tools through this interface from the gap matrix: PTY websocket.
- **FR-003**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-004**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Terminal in project tools has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Terminal in project tools happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **covered**, delivered by: AgentVerse agentd.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
