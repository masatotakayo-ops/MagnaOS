# Implementation Plan: Operability layer

**Branch**: `operability` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Maps each installed app to callable actions, tests each by asking, and scores coverage.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: AgentVerse store, NOCA worker for screen only functions, model gate

**Storage**: capability cards in the workspace database

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Sandbox needs KVM: not run here.

## Interfaces

- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- built `aurora_contracts/adapters/base.py:Op`
- to build `services/operability.py:map_app(app, sandbox)`
- to build `services/operability.py:card(function, how, risk, undo)`
- to build `services/operability.py:score(cards, runs)`
- to build `services/operability.py:publish_check(manifest)`

## Data

- Card: app, function, route (API, MCP, or screen), effect class, undo, ask phrases, last test result, app version

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| An app updates and a route breaks | score falls and the Fully operable mark is removed | to build: event `operability.route_broken`; seen by: admin | `todo test_remap_on_update` |
| The mapper marks a delete as read | effect is confirmed by a sandbox diff before use | to build: event `operability.effect_mismatch`; seen by: admin | `todo test_effect_by_sandbox_diff` |
| App text tries to instruct the mapper | runs sealed with no outside network | to build: check `mapper_egress_open`; seen by: operator | `todo test_mapper_sealed` |

## Cost

- Running: Per app: one mapping run plus one asked test per function; model requests not measured.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 1500 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): none yet.
2. To write first, each failing before its code exists:
   - `todo test_remap_on_update`: plant 'An app updates and a route breaks'; expect: score falls and the Fully operable mark is removed
   - `todo test_effect_by_sandbox_diff`: plant 'The mapper marks a delete as read'; expect: effect is confirmed by a sandbox diff before use
   - `todo test_mapper_sealed`: plant 'App text tries to instruct the mapper'; expect: runs sealed with no outside network
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
