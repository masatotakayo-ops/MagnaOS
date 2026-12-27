# Implementation Plan: Identity and front gate

**Branch**: `identity` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Keycloak token to Principal; deny by default in front of AgentVerse.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Keycloak realm, Buzz signing keys

**Storage**: pinned signing key thumbprints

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

- built `aurora_contracts/identity.py:authenticate(token, keys, issuer, audience, now)`
- built `aurora_contracts/identity.py:load_jwks(jwks, pins)`
- built `aurora_contracts/front.py:front_call(adapter, token, verify, op, desktop, args=None, **kw)`
- built `aurora_contracts/front.py:http_transport(base_url, timeout=10)`
- to build `services/identity.py:map_groups(claims)`
- to build `services/identity.py:issue_buzz_key(person)`
- to build `services/identity.py:sync_directory(since)`

## Data

- Principal: id, kind, role, desktops, clearances, owner, expiry

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A forged or expired token | refused before any adapter | now: refusal `aurora_contracts/identity.py:authenticate`; seen by: caller | `test_identity.py::test_refused_before_any_adapter_call` |
| A request with no token reaches cloudd | refused at the front | now: refusal `aurora_contracts/adapters/base.py:Adapter.call`; seen by: caller | `test_front.py::test_no_caller_is_refused_before_cloudd` |
| Keycloak rotates its key | unknown thumbprint is refused until pinned by an admin | now: refusal `aurora_contracts/identity.py:load_jwks`; seen by: caller | `todo test_key_rotation_pin` |
| A removed person holds a live token | short token life plus sign out | to build: event `identity.removed_token_used`; seen by: admin | `todo test_removed_person_signed_out` |

## Cost

- Running: token_verify 0.17 ms per call.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/identity.py` 110 lines, `aurora_contracts/front.py` 35 lines.
- To build: about 300 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_identity.py::test_refused_before_any_adapter_call`, `test_front.py::test_no_caller_is_refused_before_cloudd`.
2. To write first, each failing before its code exists:
   - `todo test_key_rotation_pin`: plant 'Keycloak rotates its key'; expect: unknown thumbprint is refused until pinned by an admin
   - `todo test_removed_person_signed_out`: plant 'A removed person holds a live token'; expect: short token life plus sign out
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
