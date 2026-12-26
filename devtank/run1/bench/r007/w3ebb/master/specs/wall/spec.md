# Feature Specification: Workforce wall of all workers

**Feature Branch**: `021-wall`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Workforce wall of all workers" (feature `wall`, mockup screen `wall`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Workforce wall of all workers on screen (Priority: P1)

A person opens the `wall` screen and uses Workforce wall of all workers.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `wall` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Workforce wall of all workers, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Workforce wall of all workers without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Workforce wall of all workers, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Workforce wall of all workers is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Workforce wall of all workers: Workforce wall of all workers.
- **FR-002**: System MUST deliver Workforce wall of all workers through this interface from the gap matrix: GET `/api/vms`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. Missing: the AURORA wall service that joins VM, sandbox, and task records.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Workforce wall of all workers has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Workforce wall of all workers happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: NOCA VM dashboard + AURORA wall service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
