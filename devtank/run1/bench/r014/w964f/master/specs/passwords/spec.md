# Feature Specification: Passwords and access: keys agents never see

**Feature Branch**: `038-passwords`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Passwords and access: keys agents never see" (feature `passwords`, mockup screen `passwords`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Passwords and access on screen (Priority: P1)

A person opens the `passwords` screen and uses Passwords and access.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `passwords` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use keys agents never see, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Passwords and access without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for keys agents never see, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Passwords and access is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Passwords and access: keys agents never see.
- **FR-002**: System MUST deliver Passwords and access through this interface from the gap matrix: Gate header insertion; app setting reveal and rotate. Checked: PUT internal secrets (service token, local only) (public) `AgentVerse-OS/cloudd/src/api.rs:61`; OpenShell CreateSecret (public) `OpenShell/proto/openshell.proto:498`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. Missing: the same for every app credential; the reveal route returns app passwords and has no authorization without the proxy.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Passwords and access has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Passwords and access happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: AgentVerse vault + gate + AURORA.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
