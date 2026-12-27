# Feature Specification: Private network: Tailscale, Headscale when air-gapped

**Feature Branch**: `043-network`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Private network: Tailscale, Headscale when air-gapped" (feature `network`, mockup screen `airgap`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Private network on screen (Priority: P1)

A person opens the `airgap` screen and uses Private network.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `airgap` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Tailscale, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Private network without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Headscale when air-gapped, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Private network is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Private network: Tailscale.
- **FR-002**: System MUST provide Private network: Headscale when air-gapped.
- **FR-003**: System MUST deliver Private network through this interface from the gap matrix: Installer and `/api/setup/tailscale/login`; AURORA service calls `AgentVerse-OS/cloudd/src/api.rs:284`. Checked: POST `/api/setup/tailscale/login` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:284`.
- **FR-004**: System MUST close this gap recorded in the gap matrix. Missing: Headscale (BSD-3-Clause, not cloned) and the air-gapped login server setting.
- **FR-005**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-006**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Private network has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Private network happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: Tailscale + Headscale + AURORA network service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
