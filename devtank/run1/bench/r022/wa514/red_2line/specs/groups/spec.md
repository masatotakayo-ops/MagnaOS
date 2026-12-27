# Feature Specification: Groups: chat, threads, forums, canvases

**Feature Branch**: `007-groups`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Groups: chat, threads, forums, canvases" (feature `groups`, mockup screen `groups`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Groups on screen (Priority: P1)

A person opens the `groups` screen and uses Groups.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `groups` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use chat, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Groups without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for canvases, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Groups is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Groups: chat.
- **FR-002**: System MUST provide Groups: threads.
- **FR-003**: System MUST provide Groups: forums.
- **FR-004**: System MUST provide Groups: canvases.
- **FR-005**: System MUST deliver Groups through this interface from the gap matrix: Relay events: create group 9007, put user 9000, remove user 9001; members 39002, roles 39003; AURORA service calls `buzz/crates/buzz-core/src/kind.rs:426`. Checked: Buzz kind 9007 create group (public) `buzz/crates/buzz-core/src/kind.rs:434`.
- **FR-006**: System MUST close this gap recorded in the gap matrix. Missing: AURORA groups service and client screen.
- **FR-007**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-008**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Groups has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Groups happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: Buzz channels + AURORA groups service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
