# Implementation Plan: Admin center

**Branch**: `admin-center` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

One console on Keycloak, Buzz memberships, AgentVerse grants, and settings.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Keycloak Admin API, Buzz, AgentVerse grants, Settings

**Storage**: none of its own; reads owners

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

No violation of the constitution to justify.

## Interfaces

- built `aurora_contracts/adapters/keycloak.py:Keycloak.build(self, op, args)`
- built `aurora_contracts/permissions.py:delegated(p, desktop)`
- built `aurora_contracts/settings.py:Settings.lock(self, key, p, value, desktop=None)`
- to build `services/admin.py:remove_person(person, principal)`
- to build `services/admin.py:matrix(desktop)`
- to build `services/admin.py:licences()`

## Data

- People, groups, roles, agents with owners and budgets, devices, policies

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A removed person keeps access in one part | removal runs all parts and reports each | to build: event `admin.removal_incomplete`; seen by: admin | `todo test_remove_everywhere` |
| A delegated admin lifts a viewer | never | now: refusal `aurora_contracts/permissions.py:check`; seen by: caller | `test_permissions.py::test_delegated_admin_never_lifts_a_viewer_or_guest` |
| The last owner is removed | refused | to build: refusal `admin.last_owner`; seen by: caller | `todo test_last_owner_kept` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/keycloak.py` 23 lines, `aurora_contracts/permissions.py` 161 lines, `aurora_contracts/settings.py` 209 lines.
- To build: about 1200 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_permissions.py::test_delegated_admin_never_lifts_a_viewer_or_guest`.
2. To write first, each failing before its code exists:
   - `todo test_remove_everywhere`: plant 'A removed person keeps access in one part'; expect: removal runs all parts and reports each
   - `todo test_last_owner_kept`: plant 'The last owner is removed'; expect: refused
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
