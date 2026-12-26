# Feature Specification: Five-question safety gate on every effect

**Feature Branch**: `028-safety`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Five-question safety gate on every effect" (feature `safety`, mockup screen `deskagent`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Five-question safety gate on every effect on screen (Priority: P1)

A person opens the `deskagent` screen and uses Five-question safety gate on every effect.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `deskagent` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Five-question safety gate on every effect, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Five-question safety gate on every effect without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Five-question safety gate on every effect, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Five-question safety gate on every effect is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Five-question safety gate on every effect: Five-question safety gate on every effect.
- **FR-002**: System MUST deliver Five-question safety gate on every effect through this interface from the gap matrix: SafetyGate.check; NOCA approval_required; AgentVerse session permission; Hover questions ported to a local model. Checked: OpenShell EvaluateHttpRequest middleware (public) `OpenShell/proto/supervisor_middleware.proto:42`; POST session permission (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:172`; Freefall confirm.request (public) `freefall/protocol/freefall-protocol.v1.json:108`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. Missing: one gate on every effect.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Five-question safety gate on every effect has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Five-question safety gate on every effect happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: Freefall SafetyGate + AURORA safety gate.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
