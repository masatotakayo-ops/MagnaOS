# Feature Specification: One search over messages, meetings, files, artifacts, people, and jobs

**Feature Branch**: `054-search`

**Created**: 2026-12-26

**Status**: Draft

**Input**: User description: "One search over messages, meetings, files, artifacts, people, and jobs" (feature `search`, mockup screen `aurora`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Use One search over messages, meetings, files, artifacts, people, and jobs on screen (Priority: P1)

A person opens the `aurora` screen and uses One search over messages, meetings, files, artifacts, people, and jobs.

**Why this priority**: The feature has no value until it works for a person.

**Independent Test**: Run each item in the functional requirements on the `aurora` screen and check the stored result.

**Acceptance Scenarios**:

1. **Given** a signed-in member with access, **When** they use One search over messages, meetings, files, artifacts, people, and jobs, **Then** the result is shown and recorded.
2. **Given** a member without access, **When** they try the same, **Then** it is refused and nothing changes.

---

### User Story 2 - Do the same by asking (Priority: P2)

A person asks AURORA for any action of One search over messages, meetings, files, artifacts, people, and jobs without opening the screen.

**Why this priority**: The constitution makes operable by asking non-negotiable.

**Independent Test**: For each screen action, send the request as text and compare the stored result with the screen action.

**Acceptance Scenarios**:

1. **Given** the same member, **When** they ask AURORA for One search over messages, meetings, files, artifacts, people, and jobs, **Then** the result equals the screen result.
2. **Given** an action the policy holds, **When** AURORA is asked, **Then** it waits for a person.

---

### Edge Cases

- What happens when the adopted part behind One search over messages, meetings, files, artifacts, people, and jobs is down? The request fails with a plain message and no partial effect.
- How does the system handle a repeated request? The same job is not applied twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide One search over messages, meetings, files, artifacts, people, and jobs: One search over messages, meetings, files, artifacts, people, and jobs.
- **FR-002**: System MUST deliver One search over messages, meetings, files, artifacts, people, and jobs through this interface from the gap matrix: buzz-search; GET project search and `/agents/api/search`. Checked: GET `/api/projects/{name}/search` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:167`; GET `/agents/api/search` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:152`.
- **FR-003**: System MUST close this gap recorded in the gap matrix. Missing: one index over meetings, files, artifacts, people, and jobs with clearance filtering.
- **FR-004**: Users MUST be able to do each of the above by asking AURORA, by text and by voice.
- **FR-005**: Every effect MUST pass the one safety gate, and an unauthenticated call MUST be refused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every screen action of One search over messages, meetings, files, artifacts, people, and jobs has a matching assistant action (count of unmatched actions is 0).
- **SC-002**: 0 effects of One search over messages, meetings, files, artifacts, people, and jobs happen without a gate decision in the record.

## Assumptions

- Gap matrix status today is **partial**, delivered by: Buzz search + AgentVerse session search + AURORA.
- Anything needing a GPU, KVM, Incus, macOS, or a cloud service is labelled not run here.
