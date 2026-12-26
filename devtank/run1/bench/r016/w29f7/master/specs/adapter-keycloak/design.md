# Implementation Plan: Keycloak adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: identity, admincenter

**Architecture**: "Keycloak (Apache 2.0) runs in each workspace"

## Summary

People and groups through the Admin REST API.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: gate, ledger

**Storage**: see Data

**Testing**: pytest; smoke test against the staging stack

**Target Platform**: Linux server; Docker staging on the owner's Mac and in the cloud through G5

**Project Type**: adapter outside the adopted parts

**Constraints**: no fork of an adopted core; data stays on the server; every effect passes the gate

**Scale/Scope**: one workspace

## Constitution Check

- Operable by asking: each built operation lists how a person asks for it.
- Adopt first: only the listed operations of the adopted part are called.
- One safety gate: effects pass the gate before the component sees them.
- Test first: the rows marked to write or confirm are written before the code.

## Interfaces

### Built (closed operation list, read from the class)

| Operation | Effect | Asked as | Required | Optional |
|---|---|---|---|---|
| list_people | read | Show the people | realm | none |
| add_person | access | Add this person | realm, body | none |
| change_person | access | Change their profile | realm, user, body | none |
| sign_out | access | Sign them out everywhere | realm, user | none |
| add_to_group | access | Add them to the group | realm, user, group | none |

### Built (functions and classes in the master)

- `aurora_contracts/adapters/keycloak.py:5` `Keycloak` methods: build

## Data

None; Keycloak is the store.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Admin token expired | fetch again once |
| 2 | User already exists | return the existing id |
| 3 | Sync partial | cursor kept; rerun |
| 4 | API differs by version | pinned at 26.8.4 |

## Cost

- Build: about 150 lines of new production code (estimate by judgment, not measured)
- Run: Image quay.io/keycloak/keycloak:26.8.4, 751 MB (measured)
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Admin token expired | fetch again once | to write or confirm |
| 2 | Inject: User already exists | return the existing id | to write or confirm |
| 3 | Inject: Sync partial | cursor kept; rerun | to write or confirm |
| 4 | Inject: API differs by version | pinned at 26.8.4 | to write or confirm |

## Stand-in

MockRealm (aurora_slice/mocks.py)

## Project Structure

- `aurora_contracts/adapters/keycloak.py`

## Complexity Tracking

No constitution violation to justify.
