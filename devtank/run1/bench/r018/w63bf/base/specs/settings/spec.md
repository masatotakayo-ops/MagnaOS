# Feature Specification: One Settings app: scopes, locks, search, history and undo, by asking

**Feature Branch**: `031-settings`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "One Settings app: scopes, locks, search, history and undo, by asking" (feature `settings`, mockup screen `settings`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use One Settings app on screen (Priority: P1)

A person opens the `settings` screen and uses One Settings app.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `settings` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use scopes, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of One Settings app without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for by asking, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind One Settings app is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide One Settings app: scopes.
- **FR-002**: System MUST provide One Settings app: locks.
- **FR-003**: System MUST provide One Settings app: search.
- **FR-004**: System MUST provide One Settings app: history and undo.
- **FR-005**: System MUST provide One Settings app: by asking.
- **FR-006**: System MUST deliver One Settings app through this interface from the gap matrix: Of 92 mockup settings, 8 are held today (Keycloak 5: name, email, passkey, passkeys for all, sign-in provider; AgentVerse 3: update channel, backup schedule, snapshots kept), 13 partly, 71 by nothing adopted. Table: `ev/split.tsv`.
- **FR-007**: System MUST close this gap recorded in the gap matrix. Keycloak (documentation, not run): users, credentials, identity providers, realm policy. AgentVerse: two whole-server documents, backups, update channel, app environment settings; no scopes, locks, history, or undo. AURORA writes the store for 71 settings, the scope and lock rules, search, history, undo, and every write-through. 25 mockup source labels name an adopted component that does not hold the setting (10 AgentVerse, 6 LiveKit, 5 Tauri).
- **FR-008**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-009**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of One Settings app has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of One Settings app happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **missing**, delivered by: AURORA settings service over Keycloak and AgentVerse.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
