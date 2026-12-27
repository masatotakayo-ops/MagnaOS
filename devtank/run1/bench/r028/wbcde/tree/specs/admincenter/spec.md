# Feature Specification: Admin center: people, roles, permissions, desktops, agents, devices, policies

**Feature Branch**: `033-admincenter`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Admin center: people, roles, permissions, desktops, agents, devices, policies" (feature `admincenter`, mockup screen `admincenter`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Admin center on screen (Priority: P1)

A person opens the `admincenter` screen and uses Admin center.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `admincenter` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use people, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Admin center without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for policies, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Admin center is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Admin center: people.
- **FR-002**: System MUST provide Admin center: roles.
- **FR-003**: System MUST provide Admin center: permissions.
- **FR-004**: System MUST provide Admin center: desktops.
- **FR-005**: System MUST provide Admin center: agents.
- **FR-006**: System MUST provide Admin center: devices.
- **FR-007**: System MUST provide Admin center: policies.
- **FR-008**: System MUST deliver Admin center through this interface from the gap matrix: Keycloak Admin REST for 10 of 13 pages (users, organisations, groups, roles, authorization services, identity providers, sessions, events); Buzz and AgentVerse for 5. Table: `ev/admin.tsv`.
- **FR-009**: System MUST close this gap recorded in the gap matrix. No manager field (org chart) and no seat licence.
- **FR-010**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-011**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Admin center has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Admin center happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **missing**, delivered by: AURORA Admin center over Keycloak, Buzz, and AgentVerse.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
