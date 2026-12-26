# Feature Specification: Agents as members: chat, mention, categories

**Feature Branch**: `006-agents`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Agents as members: chat, mention, categories" (feature `agents`, mockup screen `agents`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Agents as members on screen (Priority: P1)

A person opens the `agents` screen and uses Agents as members.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `agents` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use chat, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Agents as members without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for categories, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Agents as members is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Agents as members: chat.
- **FR-002**: System MUST provide Agents as members: mention.
- **FR-003**: System MUST provide Agents as members: categories.
- **FR-004**: System MUST deliver Agents as members through this interface from the gap matrix: Buzz role bot via kind 9000; GET and POST `/agents/api/agents`. Checked: Buzz kind 10100 agent profile (public) `buzz/crates/buzz-core/src/kind.rs:92`; GET,POST `/agents/api/agents` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:119`.
- **FR-005**: System MUST close this gap recorded in the gap matrix. Missing: bridge to agentd engines, categories.
- **FR-006**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-007**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Agents as members has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Agents as members happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: Buzz + AgentVerse engines + AURORA bridge.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
