# Feature Specification: Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz)

**Feature Branch**: `002-inbox`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz)" (feature `inbox`, mockup screen `inbox`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz) on screen (Priority: P1)

A person opens the `inbox` screen and uses Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz).

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `inbox` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz), **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz) without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz), **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz) is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz): Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz).
- **FR-002**: System MUST deliver Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz) through this interface from the gap matrix: Connectors register as MCP servers; Buzz `/query` for Buzz messages; vendor mail APIs (not in any clone). Checked: GET `/agents/api/inbox` (agent notices only) (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:114`; Buzz POST `/query` (messages) (public) `buzz/crates/buzz-relay/src/router.rs:519`; Stalwart mail server (IMAP, JMAP) (app) `AgentVerse-OS/store/stalwart-mail/manifest.yaml:24`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. No Outlook, Gmail, Teams, Zoom, or Webex client.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz) has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz) happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **missing**, delivered by: AURORA Inbox service + mail and chat connectors.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
