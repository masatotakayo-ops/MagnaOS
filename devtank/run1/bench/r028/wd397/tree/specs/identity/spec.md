# Feature Specification: Sign-in: email with passkeys, Entra ID, Active Directory, Google; directory sync

**Feature Branch**: `034-identity`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Sign-in: email with passkeys, Entra ID, Active Directory, Google; directory sync" (feature `identity`, mockup screen `identity`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Sign-in on screen (Priority: P1)

A person opens the `identity` screen and uses Sign-in.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `identity` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use email with passkeys, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Sign-in without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Google; directory sync, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Sign-in is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Sign-in: email with passkeys.
- **FR-002**: System MUST provide Sign-in: Entra ID.
- **FR-003**: System MUST provide Sign-in: Active Directory.
- **FR-004**: System MUST provide Sign-in: Google; directory sync.
- **FR-005**: System MUST deliver Sign-in through this interface from the gap matrix: OIDC to Keycloak; proxy set as the edge upstreams. Checked: Keycloak OpenID Connect (not cloned) (doc) `AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6`; edge upstream env for the AURORA proxy (public) `AgentVerse-OS/cloudd/src/config.rs:135`.
- **FR-006**: System MUST close this gap recorded in the gap matrix. Missing: the proxy; app, preview, and Coder routes are not covered by it.
- **FR-007**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-008**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Sign-in has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Sign-in happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: Keycloak + AURORA sign-in and role proxy.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
