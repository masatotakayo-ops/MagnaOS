# Implementation Plan: Passwords and Access

**Branch**: `passwords` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Model and app keys; agents never see them; the gate adds them to requests.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: AgentVerse account pools, a sealed store on the server

**Storage**: encrypted secrets; only names are listed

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

- built `aurora_contracts/gate.py:Gate.pass_through(self, p, op, args, effect, desktop, screen=None, approval=None, **kw)`
- to build `services/passwords.py:put(name, secret, principal)`
- to build `services/passwords.py:inject(request, name)`

## Data

- Secret: name, desktop, allowed apps, last use

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A secret appears in the Ledger or an event | values are never payload fields | to build: check `secret_in_ledger`; seen by: admin | `todo test_secret_never_logged` |
| An agent asks to read a key | credential effect is held, never relaxable | to build: event `decision.needed`; seen by: owner | `test_permissions.py::test_effects_are_held` |
| The server disk is copied | encryption key kept off the data volume | to build: health `secret_key_location`; seen by: operator | `todo test_key_off_volume` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/gate.py` 65 lines.
- To build: about 400 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_permissions.py::test_effects_are_held`.
2. To write first, each failing before its code exists:
   - `todo test_secret_never_logged`: plant 'A secret appears in the Ledger or an event'; expect: values are never payload fields
   - `todo test_key_off_volume`: plant 'The server disk is copied'; expect: encryption key kept off the data volume
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
