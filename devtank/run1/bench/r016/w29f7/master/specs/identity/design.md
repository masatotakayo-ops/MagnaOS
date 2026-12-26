# Implementation Plan: Identity front door and directory

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: identity, people

**Architecture**: "Identity and directory"

## Summary

One sign-in; a signing key for every person and agent.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: keycloak, buzz

**Storage**: see Data

**Testing**: pytest; smoke test against the staging stack

**Target Platform**: Linux server; Docker staging on the owner's Mac and in the cloud through G5

**Project Type**: service outside the adopted parts

**Constraints**: no fork of an adopted core; data stays on the server; every effect passes the gate

**Scale/Scope**: one workspace

## Constitution Check

- Operable by asking: each proposed interface needs an Ask phrase before release (to write).
- Adopt first: no adopted part provides this whole service.
- One safety gate: effects pass the gate before the component sees them.
- Test first: the rows marked to write or confirm are written before the code.

## Interfaces

### Built (functions and classes in the master)

- `aurora_contracts/identity.py:20` `thumbprint`(jwk)
- `aurora_contracts/identity.py:25` `load_jwks`(jwks, pins)
- `aurora_contracts/identity.py:71` `authenticate`(token, keys, issuer, audience, now)
- `aurora_contracts/identity.py:106` `signed_call`(adapter, token, verify, op, desktop, args)
- `aurora_contracts/identity.py:109` `signed_approve`(gate, token, verify, item_id)
- `aurora_contracts/front.py:12` `front_call`(adapter, token, verify, op, desktop, args)
- `aurora_contracts/front.py:16` `http_transport`(base_url, timeout)

### To build (proposed, not written yet)

- authenticate(token, pinned keys, issuer, audience) -> Principal
- POST /identity/agents (agent key)
- directory sync job: Keycloak groups to desktops, roles, clearances

## Data

Pinned JWKS thumbprints, person to Buzz key map, group mapping rules.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Signing key rotates | new thumbprint pinned by an admin; old tokens expire |
| 2 | Token with a wrong audience | refused |
| 3 | Keycloak down | no new sign-ins; existing tokens until expiry |
| 4 | Guest past end date | mapping removes access |

## Cost

- Build: about 500 lines of new production code (estimate by judgment, not measured)
- Run: Keycloak container image 751 MB (measured with docker images)
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_front.py`; `tests/test_identity.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Signing key rotates | new thumbprint pinned by an admin; old tokens expire | to write or confirm |
| 2 | Inject: Token with a wrong audience | refused | to write or confirm |
| 3 | Inject: Keycloak down | no new sign-ins; existing tokens until expiry | to write or confirm |
| 4 | Inject: Guest past end date | mapping removes access | to write or confirm |


## Project Structure

- `aurora_contracts/identity.py`
- `aurora_contracts/front.py`

## Complexity Tracking

No constitution violation to justify.
