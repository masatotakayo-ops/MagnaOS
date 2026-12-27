# Feature Specification: Meetings: start now, schedule, agents join, captions, notes

**Feature Branch**: `008-meetings`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Meetings: start now, schedule, agents join, captions, notes" (feature `meetings`, mockup screen `meetings`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Meetings on screen (Priority: P1)

A person opens the `meetings` screen and uses Meetings.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `meetings` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use start now, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Meetings without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for notes, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Meetings is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Meetings: start now.
- **FR-002**: System MUST provide Meetings: schedule.
- **FR-003**: System MUST provide Meetings: agents join.
- **FR-004**: System MUST provide Meetings: captions.
- **FR-005**: System MUST provide Meetings: notes.
- **FR-006**: System MUST deliver Meetings through this interface from the gap matrix: RoomService CreateRoom, ListParticipants; AgentSession. Checked: LiveKit RoomService.CreateRoom (public) `livekit/pkg/service/roomservice.go:82`; LiveKit webhook participant_joined (public) `livekit/pkg/telemetry/events.go:123`.
- **FR-007**: System MUST close this gap recorded in the gap matrix. Missing: scheduling, notes, consent notice; recording needs LiveKit Egress (not cloned).
- **FR-008**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-009**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Meetings has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Meetings happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: LiveKit server + LiveKit agents + AURORA meeting service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
