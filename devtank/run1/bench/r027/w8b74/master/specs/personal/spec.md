# Feature Specification: Personal mode: the person is the Owner

**Feature Branch**: `047-personal`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Personal mode: the person is the Owner" (feature `personal`, mockup screen `settings`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Personal mode on screen (Priority: P1)

A person opens the `settings` screen and uses Personal mode.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `settings` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use the person is the Owner, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Personal mode without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for the person is the Owner, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Personal mode is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Personal mode: the person is the Owner.
- **FR-002**: System MUST deliver Personal mode through this interface from the gap matrix: Proxy upstreams with one Owner.
- **FR-003**: System MUST close this gap recorded in the gap matrix. Missing: an Owner account and role.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Personal mode has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Personal mode happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: AgentVerse single user + AURORA.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
