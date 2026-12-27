# Implementation Plan: Air-gapped mode

**Branch**: `airgap` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

One admin switch; no outside call; the change is in the Ledger.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Egress fence, settings, offline bundles

**Storage**: workspace.mode events

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

The process hook is not a network boundary; the server needs a firewall rule.

## Interfaces

- built `aurora_slice/egress.py:fence(on, refused)`
- built `aurora_slice/egress.py:local(host)`
- to build `services/airgap.py:verify_bundle(path, fingerprints)`
- to build `services/airgap.py:pause_connectors(connectors)`

## Data

- Mode, who switched it, when; bundle manifest with fingerprints

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| Native code opens a socket past the hook | loading it is refused | now: event `admin.action` in `aurora_slice/core.py:Slice.fenced`; seen by: admin | `test_r13.py::test_loading_native_code_is_refused_air_gapped` |
| A member switches the mode | only an admin | now: refusal `aurora_contracts/ask.py:Ask.request`; seen by: caller | `test_slice.py::test_only_an_admin_switches_air_gap` |
| Another container reaches out | compose network has no outside route | to build: check `outside_route_open`; seen by: operator | `todo test_compose_internal_network` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_slice/egress.py` 129 lines.
- To build: about 250 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_r13.py::test_loading_native_code_is_refused_air_gapped`, `test_slice.py::test_only_an_admin_switches_air_gap`.
2. To write first, each failing before its code exists:
   - `todo test_compose_internal_network`: plant 'Another container reaches out'; expect: compose network has no outside route
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
