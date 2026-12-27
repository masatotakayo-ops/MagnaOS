# Feature Specification: Decide: one approval queue with evidence and undo

**Feature Branch**: `003-decide`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Decide: one approval queue with evidence and undo" (feature `decide`, mockup screen `decide`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Decide on screen (Priority: P1)

A person opens the `decide` screen and uses Decide.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `decide` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use one approval queue with evidence and undo, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Decide without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for one approval queue with evidence and undo, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Decide is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Decide: one approval queue with evidence and undo.
- **FR-002**: System MUST deliver Decide through this interface from the gap matrix: GET `/agents/api/inbox`; POST session permission; NOCA respond; OpenShell ApproveDraftChunk. Checked: POST session permission (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:172`; OpenShell ApproveDraftChunk (public) `OpenShell/proto/openshell.proto:818`; NOCA task respond approve or deny (public) `NOCA/cmd/task.go:185`; Buzz kind 46030 approval grant (public) `buzz/crates/buzz-core/src/kind.rs:709`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. Missing: one queue across AgentVerse, NOCA, and OpenShell, evidence, and undo.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Decide has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Decide happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: AgentVerse Inbox + NOCA and OpenShell approvals + AURORA Decide service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
