# Feature Specification: Earned autonomy: Propose, Act with review, Act and report

**Feature Branch**: `027-autonomy`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Earned autonomy: Propose, Act with review, Act and report" (feature `autonomy`, mockup screen `learn`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Earned autonomy on screen (Priority: P1)

A person opens the `learn` screen and uses Earned autonomy.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `learn` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Propose, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Earned autonomy without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Act and report, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Earned autonomy is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Earned autonomy: Propose.
- **FR-002**: System MUST provide Earned autonomy: Act with review.
- **FR-003**: System MUST provide Earned autonomy: Act and report.
- **FR-004**: System MUST deliver Earned autonomy through this interface from the gap matrix: Answers session permission requests according to trust level; reads agent policy. Checked: GET,PUT `/api/agents/policy` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:184`; Buzz kind 30181 agent role grant (public) `buzz/crates/buzz-core/src/kind.rs:150`.
- **FR-005**: System MUST close this gap recorded in the gap matrix. No trust levels in AgentVerse.
- **FR-006**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-007**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Earned autonomy has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Earned autonomy happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **missing**, delivered by: AURORA autonomy service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
