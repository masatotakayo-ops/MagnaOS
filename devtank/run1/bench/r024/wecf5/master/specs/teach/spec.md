# Feature Specification: Teach by showing: record, turn into routine, replay check

**Feature Branch**: `022-teach`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Teach by showing: record, turn into routine, replay check" (feature `teach`, mockup screen `flows`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Teach by showing on screen (Priority: P1)

A person opens the `flows` screen and uses Teach by showing.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `flows` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use record, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Teach by showing without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for replay check, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Teach by showing is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Teach by showing: record.
- **FR-002**: System MUST provide Teach by showing: turn into routine.
- **FR-003**: System MUST provide Teach by showing: replay check.
- **FR-004**: System MUST deliver Teach by showing through this interface from the gap matrix: Freefall Recording class. Checked: Freefall routines.set (public) `freefall/protocol/freefall-protocol.v1.json:101`; NOCA task events (public) `NOCA/cmd/task.go:101`.
- **FR-005**: System MUST close this gap recorded in the gap matrix. Missing: recording a person's own demonstration and a sealed replay check.
- **FR-006**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-007**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Teach by showing has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Teach by showing happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: Freefall routines + NOCA replay + AURORA recorder.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
