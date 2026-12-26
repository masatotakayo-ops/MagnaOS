# AURORA OS: design at gate G4

This is the one design document. It merges E0086 (slice and contracts), E0088 (stand-in register),
E0091 (smoke command), E0092 (staging stack), E0093 (designs per service), E0094 (the previous master),
E0095 (agent in LiveKit, budget), E0096 (real Buzz), E0097 and E0098 (two desktops), and E0099 (restart).
Paths are relative to this folder.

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
| POST /say | text, desktop (an Owner or Admin who names none sets all of theirs) | 409 not understood, not allowed, or budget |
| POST /decide | id, decision, desktop | 403 other desktop, 409 may not decide |
| POST /budget | amount, desktop | 409 unless a person who is owner, admin, or delegated admin; a raise returns the held Decide item |
| POST /group | desktop | 409 unless an owner or admin; returns the held Decide item, or nothing if the group exists |
| POST /meeting/token | room, desktop | 403 other desktop, 409 room of another desktop |
| POST /model/ask | text, desktop | 409 not allowed, 503 model down |

Data: volume `ledger` holds per desktop `ledger.jsonl`, `head.json`, the signing key, the budget a person
set (as Ledger state), the stand-in worker's files, and the group set-up steps already done (Ledger state). Volume `pg` holds Buzz events.
Volume `kc` keeps Keycloak's keys, so a sign-in token survives a restart (E0099).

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
| The relay fails while the group is being made | Decide asks again and goes on from the last step | `tests/test_gate_setup.py`, mock relay |
| An older copy of the ledger volume is restored | the chain still verifies; only the counts seen before show it | `deploy/restart_check.sh`, `anchor_red.sh` |
| The ledger volume is lost but PostgreSQL is kept | the slice would try to make the same channel again; not tested | open |

### 3.1 The two set-up effects pass the safety gate

Setting up a Buzz group and raising a desktop budget are held in Decide, approved once, and recorded.

| Effect | Gate effect | Who may approve | While held | After one yes |
|---|---|---|---|---|
| Set up the group | access (never relaxable) | owner or admin of the desktop | 0 members on the relay | private stream, 5 members, 5 adapter calls in the Ledger |
| Raise a budget | pay (never relaxable) | owner or admin of the desktop | old limit stays | new limit; a job stopped by budget can then be approved |

- At start the workspace only asks for each group. Until an admin approves, a send to it fails and is
  held again. The calls go through the Buzz adapter, each one past the gate and into the Ledger.
- Lowering a budget applies at once, because it only tightens. A newer request replaces an open raise.
  Saying "set the budget to 9" or "raise the budget to 9" takes the same path.
- The admin who asks may also approve. A second person is not required (open for the owner).
- Live result, on each desktop's group: 0 members while held, 3 attempts refused (member, other desktop,
  member asking), one yes, a second yes refused (409). Budget: unchanged after 3 refused attempts.
- The same check on the previous master fails 3 of 3 (no approval in the Ledger, raise applied at once).
  Six planted faults in the code are each caught by `tests/test_gate_setup.py` (6 of 6).

### 3.2 Carried from the round 17 entries

- LiveKit (E0095): the agent token is listen only (cannot publish), checked on the participant list the
  server keeps. E0095 also saw 4 bad tokens refused with 401 (21 of 21 checks; wrong secret turns 3 red).
- Buzz (E0096): a Buzz group refuses the agent ("members must be people") and a direct message of 10 is
  refused, so an AURORA group is a private stream. Relay membership is not required yet, and the agent
  add policy is not set to owner_only.
- Two desktops (E0097): 87 of 87 live checks with five users; all 32 approve and deny attempts by wrong
  users refused; 7 of 7 planted faults caught. (E0098): a finance person asking for status on one shared
  engine sees the plant job, so each desktop has its own engine; a same-desktop colleague cannot approve.
- Restart (E0099): 142 Ledger entries, 3 jobs, and 2 open items survived; an older Ledger copy passed
  verification and failed 9 other checks. Verification alone is not proof of a full restart.

## 4. Tests

- One command against a running stack: `sh deploy/smoke.sh NAME`. Result here, twice on one stack:
  **36 passed, 0 failed, 0 skipped** (8 service checks, Redis, PostgreSQL, the Buzz image, the checks
  inside the stack, 3 gate checks, 9 sign-in and story checks, 4 live checks). The gate checks run first.
  It needs only `sh` and `docker` on the host, so it is the same command on the Mac;
  **the Mac run has not been done**.
- Two jobs at once: lena on Plant and pete on Finance; each is refused (403) on the other's state, Ledger
  feed, Decide items, and approvals; both finish.
- An agent joins LiveKit 1.14.1 with its own token (101 and listed as `agent:plant:yield-analyst`, cannot
  publish); a changed signature and a wrong secret get 401. No audio or video is sent.
- Restart: `sh deploy/restart_check.sh NAME`, which also compares with the counts seen before.

| Desktop | Before down | After up | After approval |
|---|---|---|---|
| plant | 7 jobs (1 held), 1 open, 358 entries, 6 messages | 7 (1 held), 1 open, 359 entries, 6 | 7 done, 0 open, 372 entries, 7 |
| finance | 3 jobs (1 held), 1 open, 150 entries, 2 messages | 3 (1 held), 1 open, 151 entries, 2 | 3 done, 0 open, 164 entries, 3 |

  The chain verified at all three points. The one extra entry after up records the restore.
- Full test folder on this tree: 711 passed, 10 skipped (two runs, 59 s and 324 s). The contract break
  run (`sh test.sh`) was not repeated: no contract file changed. The previous master's 6 planted breaks on
  the live stack were not repeated on this tree.

## 5. Cost, build plan, and open items

- {N} designs, {BUILT} built and {PLANNED} planned interfaces, {FAILS} failure modes ({TESTED} with an existing test,
  {TODO} still to write), about {LINES} lines still to build (estimates, not measured; a line can serve more
  than one design). Licence fee for AURORA code: none. Price per model run: not measured.
- Test plan for the build, per service: contract tests first, then each `todo` test written failing before
  its code, then the same tests against the real part in staging, then on the server.
- Not real yet: NOCA sandboxes, AgentVerse projects, the model, mail, tool hands, the firewall, the witness.
- Open: Buzz signing is plain Python and not constant time; `core.cloud_model` is not routed through
  `model.Model`; drafting is still a template; an outsider's Buzz query returns an empty list, not a
  refusal; a workspace setting said by an admin reaches each desktop engine in turn (tested without the
  stack), but there is no single holder and no single Work Ledger; one person may both ask for and
  approve a set-up effect; budget warns at 80 percent while the architecture says past 80 (owner to
  confirm) and the warning is not yet shown on the live stack; the worker jail does not run in the alpine
  image (E0088), which matters only when a worker runs code.

## 5a. Where entries disagreed

- E0094 and E0096 each built a Buzz transport. Kept E0094's `buzz_live.py`: it was run with both desktops
  and a restart. E0096's findings are kept above.
- E0097 (`workspace.py`) and E0098 and E0094 (one engine per desktop in the service) each split desktops.
  Kept E0094's, which runs with real Buzz; all three agree on one engine and Ledger per desktop. E0098
  refuses workspace settings at these doors, E0097 applies an admin's sentence to all their desktops.
  Kept E0097's: it has the stronger evidence (87 checks), and an air-gap must not miss a desktop.
- E0095 and E0094 each raised budgets. Kept E0094's call, now behind the gate (3.1). Kept E0095's listen
  only agent token, the narrower right.
- E0091 names the AURORA service `aurora` and tests a fixture; E0092 names it `slice` and runs the real
  images. Kept E0092's stack, because it was run with the real parts, and E0091's checks, pointed at it.
- E0092 says the slice keeps Buzz in memory and calls neither LiveKit nor the model. Replaced here by the
  live runs above.
- E0090 (rejected) and E0093 both write the designs. Kept E0093: accepted, and its list comes from the
  architecture document.
- E0088 found no model adapter. `aurora_slice/model.py` adds one; the AgentVerse adapter gap stays.

