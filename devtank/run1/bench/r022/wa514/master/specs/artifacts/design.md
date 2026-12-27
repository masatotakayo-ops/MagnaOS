# Implementation Plan: Artifacts

**Branch**: `artifacts` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Every version in the project's git, large files in storage, every change signed; class follows data.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: AgentVerse file and git API, storage.s3 capability

**Storage**: project git and object storage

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

- built `aurora_contracts/adapters/agentverse.py:safe_path(root, rel)`
- built `aurora_contracts/permissions.py:classify_output(sources)`
- to build `services/artifacts.py:save(job, path, content, sources)`
- to build `services/artifacts.py:share(artifact, target, principal)`
- to build `services/artifacts.py:history(artifact)`

## Data

- Artifact: id, project, path, version, class, sources, job

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A dangling link writes outside the project | refused by the file adapter | now: refusal `aurora_contracts/adapters/agentverse.py:safe_path`; seen by: caller | `test_front.py::test_a_link_out_of_the_project_is_refused_before_cloudd` |
| A summary of confidential data goes to an open group | class follows sources | now: refusal `aurora_contracts/permissions.py:check`; seen by: caller | `test_permissions.py::test_classification_follows_data` |
| An external link never expires | expiry is required | to build: refusal `artifacts.no_expiry`; seen by: caller | `todo test_external_link_expires` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/agentverse.py` 71 lines, `aurora_contracts/permissions.py` 154 lines.
- To build: about 600 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_front.py::test_a_link_out_of_the_project_is_refused_before_cloudd`, `test_permissions.py::test_classification_follows_data`.
2. To write first, each failing before its code exists:
   - `todo test_external_link_expires`: plant 'An external link never expires'; expect: expiry is required
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
