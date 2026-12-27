# Feature Specification: Voice: hold to talk, read aloud, on the server

**Feature Branch**: `030-voice`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Voice: hold to talk, read aloud, on the server" (feature `voice`, mockup screen `voice`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Voice on screen (Priority: P1)

A person opens the `voice` screen and uses Voice.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `voice` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use hold to talk, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Voice without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for on the server, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Voice is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Voice: hold to talk.
- **FR-002**: System MUST provide Voice: read aloud.
- **FR-003**: System MUST provide Voice: on the server.
- **FR-004**: System MUST deliver Voice through this interface from the gap matrix: POST `/agents/api/voice/transcribe`, speak. Checked: POST `/agents/api/voice/transcribe` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:158`; POST `/agents/api/voice/speak` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:157`.
- **FR-005**: System MUST close this gap recorded in the gap matrix. Missing: speech models on the server and hold-to-talk for the whole system.
- **FR-006**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-007**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Voice has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Voice happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: AgentVerse voice + local speech server + AURORA.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
