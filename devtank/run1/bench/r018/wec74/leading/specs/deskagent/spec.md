# Feature Specification: Desktop agent: Freefall connected, Skyfall offline

**Feature Branch**: `029-deskagent`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Desktop agent: Freefall connected, Skyfall offline" (feature `deskagent`, mockup screen `deskagent`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Desktop agent on screen (Priority: P1)

A person opens the `deskagent` screen and uses Desktop agent.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `deskagent` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Freefall connected, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Desktop agent without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Skyfall offline, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Desktop agent is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Desktop agent: Freefall connected.
- **FR-002**: System MUST provide Desktop agent: Skyfall offline.
- **FR-003**: System MUST deliver Desktop agent through this interface from the gap matrix: Freefall MCP, 9 tools: observe, run_task, task_status, tasks, act, point, decide, stop, set_mode. Skyfall MCP over stdio, 9 tools: look, click, type, press, scroll, drag, open, screenshot, stop (table 1.1). Relay on the device: forwards only listed tools and one step line per gate decision; refuses freefall_run_task, point, decide, set_mode, and the point and task add lines inside freefall_act. Transport: loopback relay `ws://127.0.0.1` `/v1/session` for Freefall, stdio client of Skyfall --mcp.
- **FR-004**: System MUST close this gap recorded in the gap matrix. Missing: one AURORA Device Bridge per computer, one authenticated brain per person, and a connected-client check.
- **FR-005**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-006**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Desktop agent has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Desktop agent happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: Freefall (MCP, brain to client envelope) + Skyfall (MCP) + AURORA Device Bridge.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
