# AURORA OS: design at gate G4

This is the one design document. It merges E0086 (slice and contracts), E0088 (stand-in register),
E0091 (smoke command), E0092 (staging stack), and E0093 (designs per service), and it closes the four
open slots of round 17. Paths are relative to this folder.

## 1. Shape

A request becomes a job. A worker drafts. The safety gate holds every effect. A person approves in
Decide. AURORA sends the approved bytes through its own adapter, a checker reads them back, and the
signed Work Ledger records each step. Adopted parts are used at pinned versions and reached only
through adapters. In staging, each desktop has its own engine and its own Ledger, so jobs, Decide
items, budgets, and records of one desktop are not reachable from another.

## 2. Staging stack (L2)

One file, `deploy/compose.yaml`. No published host port, no stored secret (`deploy/up.sh` writes
`deploy/.env` once). Every service has a health check that fails when what the next service needs is broken.

| Service | Image | Health check asks for | Measured memory |
|---|---|---|---|
| postgres | postgres:17 | a connection over TCP | 97 MiB |
| redis | redis:7.2-alpine (7.2.17) | PONG with the password | 4 MiB |
| buzz | aurora/buzz:82f5941 (pinned commit 82f5941; on the Mac compose builds it) | readiness | 10 MiB |
| keycloak | quay.io/keycloak/keycloak:26.8.4 | the realm signing key | 625 MiB |
| livekit | livekit/livekit-server:v1.14.1 | signalling answers | 17 MiB |
| model | python:3.12-alpine, `deploy/staging/model.py` | the named model can be asked for | 12 MiB |
| contracts | python:3.12-alpine | an unsigned caller is refused with 401 | 15 MiB |
| slice | python:3.12-alpine, `deploy/staging/slice_service.py` | 401 for unsigned, both Ledgers verify | 17 MiB |

The model is one setting. Here the service answers with fixed text (a stand-in). On the Mac set
`AURORA_MODEL` to an Ollama model; the service passes calls to `host.docker.internal:11434`.
Memory is one reading of an idle stack after two smoke runs, about 0.8 GiB in total.

## 3. Staging interfaces, data, and failure modes

Calls of the slice service (all need a Keycloak token; the token's desktops decide what opens):

| Call | Body | Refusals |
|---|---|---|
| GET /state?desktop=D | | 401 no token, 403 other desktop |
| POST /say | text, desktop | 409 not understood, not allowed, or budget |
| POST /decide | id, decision, desktop | 403 other desktop, 409 may not decide |
| POST /budget | amount, desktop | 409 unless a person who is owner, admin, or delegated admin; returns the held Decide item, nothing changes yet |
| POST /meeting/token | room, desktop | 403 other desktop, 409 room of another desktop |
| POST /model/ask | text, desktop | 409 not allowed, 503 model down |

Data: volume `ledger` holds per desktop `ledger.jsonl`, `head.json`, the signing key, the budget a person
set (as Ledger state), the stand-in worker's files, and `buzz-group.json`. Volume `pg` holds Buzz events.

**The two workspace effects pass the safety gate.** Setting up a group's Buzz stream and setting a
desktop budget are calls of one adapter (`aurora_slice/admin_effects.py`, effect `access`, which no rule
may relax). Each is held in Decide, approved once, and recorded (`decision.needed`, `decision.done`,
`admin.action`). After a fresh start an admin approves one group item per desktop before agents can post.
Live stack, counted in Buzz's PostgreSQL and the Plant Ledger file:

| State | Buzz channels, members | Ledger group calls, budget changes | A job with budget 0 asked for |
|---|---|---|---|
| Before this change, nobody approved | 2, 10 | 0, 1 | refused: the budget changed with no approval |
| Fresh stack, after member and other desktop tried to approve | 0, 0 | 0, 0 | starts: the budget did not change |
| After one approval each on Plant; a second approval gets 409 | 1, 5 (Plant) | 1, 1 | refused by budget |

Buzz object used for an AURORA group: a **private stream**. Buzz's own group type refuses agents, and a
direct message stops at 9 people. The workspace admin creates it, the person is a member, the agent and
AURORA's checker are bot members, and each desktop has its own keys and channel. The message is posted
and read back through the slice's Buzz adapter, and read again from the relay as the person.

| What breaks | What happens | Proof |
|---|---|---|
| A new process forgets which relay key is which agent | the job goes to replan; found by the first restart run and fixed | `tests/test_staging.py`, `live_breaks.py` |
| A budget is too low | nothing runs, Decide shows the reason, an admin raises it, the job continues | smoke, unit test |
| The stack goes down | jobs, Decide items, and the signed chain survive; held jobs complete after approval | `deploy/restart_check.sh` |
| The relay is down during a send | the approval is dropped and the send is held again | `test_slice.py` with the mock relay; not run on the real one |
| The ledger volume is lost but PostgreSQL is kept | the slice would try to make the same channel again; not tested | open |

## 4. Tests

- One command against a running stack: `sh deploy/smoke.sh NAME`. Result here, on one stack:
  **37 passed, 0 failed, 0 skipped** on a fresh stack and 33 on the second run, when the groups already exist (8 service checks, Redis, PostgreSQL, the Buzz image, 9 checks inside
  the stack, 9 sign-in and story checks, 4 group approval checks on the first run, 4 live checks). It needs only `sh` and `docker` on the host, so it
  is the same command on the Mac; **the Mac run has not been done**.
- Two jobs at once: lena on Plant and pete on Finance; each is refused (403) on the other's state, Ledger
  feed, Decide items, and approvals; both finish.
- An agent joins LiveKit 1.14.1 with its own token (101 and listed as `agent:plant:yield-analyst`); a changed
  signature and a wrong secret get 401. No audio or video is sent.
- Restart: `sh deploy/restart_check.sh NAME`. On a loaded machine the last run was finished in a second
  command (stack up, then `live_check.py finish`).

| Desktop | Before down | After up | After approval |
|---|---|---|---|
| plant | 2 jobs (1 held), 1 open, 88 entries, 1 message | 2 (1 held), 1 open, 89 entries, 1 | 2 done, 0 open, 102 entries, 2 |
| finance | 1 job (held), 1 open, 48 entries, 0 messages | 1 (held), 1 open, 49 entries, 0 | 1 done, 0 open, 62 entries, 1 |

  The chain verified at all three points. The one extra entry after up records the restore.
- Full suite on this tree: 710 passed, 10 skipped (two parts, 205 s and 198 s). Planted breaks on the live stack:
  6 of 6 caught on the round 17 tree, not rerun. Making both workspace effects unheld fails 6 tests.

## 5. Cost, build plan, and open items

- {N} designs, {BUILT} built and {PLANNED} planned interfaces, {FAILS} failure modes ({TESTED} with an existing test,
  {TODO} still to write), about {LINES} lines still to build (estimates, not measured; a line can serve more
  than one design). Licence fee for AURORA code: none. Price per model run: not measured.
- Test plan for the build, per service: contract tests first, then each `todo` test written failing before
  its code, then the same tests against the real part in staging, then on the server.
- Not real yet: NOCA sandboxes, AgentVerse projects, the model, mail, tool hands, the firewall, the witness.
- Open: a set-up cut off part way asks a person again, and whether Buzz accepts the repeated create is not
  tested; Buzz signing is plain Python and not
  constant time; `core.cloud_model` is not routed through `model.Model`; drafting is still a template; an
  outsider's Buzz query returns an empty list, not a refusal; settings are per desktop engine, so a
  workspace-wide setting is not yet shared between engines; the worker jail does not run in the alpine
  image (E0088), which matters only when a worker runs code.

## 5a. Where entries disagreed

- E0091 names the AURORA service `aurora` and tests a fixture; E0092 names it `slice` and runs the real
  images. Kept E0092's stack, because it was run with the real parts, and E0091's checks, pointed at it.
- E0092 says the slice keeps Buzz in memory and calls neither LiveKit nor the model. Replaced here by the
  live runs above.
- E0090 (rejected) and E0093 both write the designs. Kept E0093: accepted, and its list comes from the
  architecture document.
- E0088 found no model adapter. `aurora_slice/model.py` adds one; the AgentVerse adapter gap stays.

