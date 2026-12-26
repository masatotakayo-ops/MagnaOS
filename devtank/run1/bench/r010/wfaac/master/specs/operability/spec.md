# Feature Specification: Every app fully operable by asking AURORA and by voice

**Feature Branch**: `053-operability`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Every app fully operable by asking AURORA and by voice" (feature `operability`, mockup screen `aurora`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Every app fully operable by asking AURORA and by voice on screen (Priority: P1)

A person opens the `aurora` screen and uses Every app fully operable by asking AURORA and by voice.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `aurora` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Every app fully operable by asking AURORA and by voice, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Every app fully operable by asking AURORA and by voice without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Every app fully operable by asking AURORA and by voice, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Every app fully operable by asking AURORA and by voice is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Every app fully operable by asking AURORA and by voice: Every app fully operable by asking AURORA and by voice.
- **FR-002**: System MUST deliver Every app fully operable by asking AURORA and by voice through this interface from the gap matrix: Drives apps via MCP, NOCA workers, and the HTTP APIs behind the proxy. Checked: GET,POST `/api/projects/{name}/mcp` (registers an AURORA MCP server per project) (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:168`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. AgentVerse states it is not voice controlled.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Every app fully operable by asking AURORA and by voice has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Every app fully operable by asking AURORA and by voice happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **missing**, delivered by: AURORA kernel (operability and Ask).
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
