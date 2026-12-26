# Feature Specification: Screen workers in sealed sandboxes with Watch

**Feature Branch**: `020-workers`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Screen workers in sealed sandboxes with Watch" (feature `workers`, mockup screen `stage`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Screen workers in sealed sandboxes with Watch on screen (Priority: P1)

A person opens the `stage` screen and uses Screen workers in sealed sandboxes with Watch.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `stage` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Screen workers in sealed sandboxes with Watch, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Screen workers in sealed sandboxes with Watch without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Screen workers in sealed sandboxes with Watch, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Screen workers in sealed sandboxes with Watch is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Screen workers in sealed sandboxes with Watch: Screen workers in sealed sandboxes with Watch.
- **FR-002**: System MUST deliver Screen workers in sealed sandboxes with Watch through this interface from the gap matrix: NOCA task store respond and resume; openshell sandbox create; gRPC CreateSandbox, ExecSandbox.
- **FR-003**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-004**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Screen workers in sealed sandboxes with Watch has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Screen workers in sealed sandboxes with Watch happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **covered**, delivered by: NOCA + OpenShell; AURORA gate adapter answers NOCA's pause.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
