# Feature Specification: Devices and the phone app

**Feature Branch**: `042-devices`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Devices and the phone app" (feature `devices`, mockup screen `devices`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Devices and the phone app on screen (Priority: P1)

A person opens the `devices` screen and uses Devices and the phone app.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `devices` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Devices and the phone app, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Devices and the phone app without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Devices and the phone app, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Devices and the phone app is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Devices and the phone app: Devices and the phone app.
- **FR-002**: System MUST deliver Devices and the phone app through this interface from the gap matrix: Push subscribe; Tauri invoke_handler; AURORA service calls `AgentVerse-OS/agents/src/main.rs:161`. Checked: Tauri plugin API (public) `tauri/crates/tauri/src/app.rs:639`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. Missing: Tauri shell, phone app packaging, and a device list.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Devices and the phone app has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Devices and the phone app happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: AgentVerse PWA + Tauri + AURORA device service.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
