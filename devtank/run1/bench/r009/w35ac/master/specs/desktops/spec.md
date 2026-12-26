# Feature Specification: Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows

**Feature Branch**: `046-desktops`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows" (feature `desktops`, mockup screen `work`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows on screen (Priority: P1)

A person opens the `work` screen and uses Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `work` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows: Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows.
- **FR-002**: System MUST deliver Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows through this interface from the gap matrix: `/api/projects`, `/api/agents/layout`. Checked: GET,PUT `/api/agents/layout` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:238`; GET,POST `/api/projects` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:133`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. No grouping of projects, apps, agents, and windows.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **missing**, delivered by: AURORA desktops service over AgentVerse projects.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
