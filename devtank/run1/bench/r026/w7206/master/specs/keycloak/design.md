# Implementation Plan: Keycloak

**Branch**: `keycloak` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Sign-in broker and directory through the Admin REST API.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the Keycloak public interface, pinned

**Storage**: Keycloak's database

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
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/keycloak.py:import_realm(path)`

## Data

- Ops: list_people, add_person, change_person, sign_out, add_to_group

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A person is added without a yes | held as an access effect | now: refusal `aurora_contracts/gate.py:Gate.pass_through`; seen by: caller | `test_adapters.py::test_keycloak` |
| Directory sync removes many people at once | held above a limit for an owner | to build: event `decision.needed`; seen by: owner | `todo test_mass_removal_held` |
| The realm drifts from the Admin API file | run against the real container | to build: health `keycloak_admin_routes`; seen by: operator | `todo test_realm_routes_live` |
| A realm group or role names another person's desktop | personal desktop keys are reserved, and only their owner resolves to them | now: refusal `aurora_slice/desktops.py:resolve`; seen by: caller | `test_desktops.py::test_no_realm_group_or_role_opens_another_persons_desktop` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/keycloak.py` 23 lines, `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 250 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_keycloak`, `test_desktops.py::test_no_realm_group_or_role_opens_another_persons_desktop`.
2. To write first, each failing before its code exists:
   - `todo test_mass_removal_held`: plant 'Directory sync removes many people at once'; expect: held above a limit for an owner
   - `todo test_realm_routes_live`: plant 'The realm drifts from the Admin API file'; expect: run against the real container
3. Live: Run the five operations against keycloak 26.8.4; routes rest on documentation today.
