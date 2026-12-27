# Feature Specification: Languages: English, Arabic right to left, Russian, Ukrainian, Spanish

**Feature Branch**: `052-languages`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Languages: English, Arabic right to left, Russian, Ukrainian, Spanish" (feature `languages`, mockup screen `settings`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Languages on screen (Priority: P1)

A person opens the `settings` screen and uses Languages.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `settings` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use English, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Languages without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Spanish, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Languages is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Languages: English.
- **FR-002**: System MUST provide Languages: Arabic right to left.
- **FR-003**: System MUST provide Languages: Russian.
- **FR-004**: System MUST provide Languages: Ukrainian.
- **FR-005**: System MUST provide Languages: Spanish.
- **FR-006**: System MUST deliver Languages through this interface from the gap matrix: Dictionary definitions in the desktop. Checked: closed language union in define.ts (internal) `AgentVerse-OS/desktop/src/lib/i18n/define.ts:4`.
- **FR-007**: System MUST close this gap recorded in the gap matrix. Missing: Arabic and right to left layout.
- **FR-008**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-009**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Languages has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Languages happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: AgentVerse i18n + AURORA.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
