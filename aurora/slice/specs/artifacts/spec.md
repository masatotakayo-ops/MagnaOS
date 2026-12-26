# Feature Specification: Artifacts: documents, sheets, decks, apps, code, media with versions

**Feature Branch**: `004-artifacts`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Artifacts: documents, sheets, decks, apps, code, media with versions" (feature `artifacts`, mockup screen `artifacts`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Artifacts on screen (Priority: P1)

A person opens the `artifacts` screen and uses Artifacts.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `artifacts` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use documents, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Artifacts without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for media with versions, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Artifacts is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Artifacts: documents.
- **FR-002**: System MUST provide Artifacts: sheets.
- **FR-003**: System MUST provide Artifacts: decks.
- **FR-004**: System MUST provide Artifacts: apps.
- **FR-005**: System MUST provide Artifacts: code.
- **FR-006**: System MUST provide Artifacts: media with versions.
- **FR-007**: System MUST deliver Artifacts through this interface from the gap matrix: PUT project file; Store install for editors. Checked: Buzz kind 45010 artifact (public) `buzz/crates/buzz-core/src/kind.rs:697`; GET `/api/files/{root}/read` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:275`.
- **FR-008**: System MUST close this gap recorded in the gap matrix. No versioned artifact model.
- **FR-009**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-010**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Artifacts has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Artifacts happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **missing**, delivered by: AURORA Artifacts service + adopted editors.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
