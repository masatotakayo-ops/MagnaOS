# Feature Specification: People: direct messages, profiles, presence

**Feature Branch**: `005-people`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "People: direct messages, profiles, presence" (feature `people`, mockup screen `people`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use People on screen (Priority: P1)

A person opens the `people` screen and uses People.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `people` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use direct messages, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of People without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for presence, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind People is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide People: direct messages.
- **FR-002**: System MUST provide People: profiles.
- **FR-003**: System MUST provide People: presence.
- **FR-004**: System MUST deliver People through this interface from the gap matrix: Signed events over relay `/events` and `/query`; kinds profile, DM open, presence; AURORA service calls `buzz/crates/buzz-relay/src/router.rs:518`. Checked: Buzz POST `/events` (signed) (public) `buzz/crates/buzz-relay/src/router.rs:518`; Buzz kind 9000 put user (public) `buzz/crates/buzz-core/src/kind.rs:426`.
- **FR-005**: System MUST close this gap recorded in the gap matrix. Missing: AURORA people service (Keycloak sign-in to Buzz key, key custody, client screen).
- **FR-006**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-007**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of People has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of People happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: Buzz + AURORA people service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
