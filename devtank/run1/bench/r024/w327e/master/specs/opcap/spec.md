# Feature Specification: Operability layer: capability cards, coverage score, fully operable badge

**Feature Branch**: `019-opcap`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Operability layer: capability cards, coverage score, fully operable badge" (feature `opcap`, mockup screen `opcap`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Operability layer on screen (Priority: P1)

A person opens the `opcap` screen and uses Operability layer.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `opcap` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use capability cards, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Operability layer without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for fully operable badge, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Operability layer is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Operability layer: capability cards.
- **FR-002**: System MUST provide Operability layer: coverage score.
- **FR-003**: System MUST provide Operability layer: fully operable badge.
- **FR-004**: System MUST deliver Operability layer through this interface from the gap matrix: GET `/api/openapi.json` (lists only 33 cloudd handlers); Store app list. Checked: GET `/api/openapi.json` (33 handlers only, E0005) (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:298`.
- **FR-005**: System MUST close this gap recorded in the gap matrix. Nothing maps or scores app functions.
- **FR-006**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-007**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Operability layer has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Operability layer happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **missing**, delivered by: AURORA operability service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
