# AURORA OS: design at gate G4

This is the one design document. It merges E0086 (slice and contracts), E0088 (stand-in register),
E0091 (smoke command), E0092 (staging stack), E0093 (designs per service), and E0094 (the last master),
and it carries in E0095 to E0099. It routes the two access changes through the safety gate.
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
| GET /state?desktop=D (also gives `budget` and `warnings`) | | 401 no token, 403 other desktop |
| POST /say | text, desktop | 409 not understood, not allowed, or budget |
| POST /decide | id, decision, desktop | 403 other desktop, 409 may not decide |
| POST /budget | amount, desktop | returns `held`: the Decide item id. 409 unless a person who is owner, admin, or delegated admin |
| POST /meeting/token | room, desktop | 403 other desktop, 409 room of another desktop |
| POST /model/ask | text, desktop | 409 not allowed, 503 model down |

Data: volume `ledger` holds per desktop `ledger.jsonl`, `head.json`, the signing key, the budget a person
set (as Ledger state), and the stand-in worker's files. Volume `pg` holds Buzz events. Volume `kc` keeps
Keycloak's data, so a sign-in survives a restart.

Buzz object used for an AURORA group: a **private stream**. Buzz's own group type refuses agents, and a
direct message stops at 9 people. The workspace admin creates it, the person is a member, the agent and
AURORA's checker are bot members, and each desktop has its own keys and channel. The set-up is one held
access change (below); the relay gets nothing before the yes. The message is posted
and read back through the slice's Buzz adapter, and read again from the relay as the person.

| What breaks | What happens | Noticed while running by, and who sees it | Proof |
|---|---|---|---|
| A new process forgets which relay key is which agent | the job goes to replan; found by the first restart run and fixed | now: event `verify.fail` in the Ledger feed; admin | `tests/test_staging.py`, `live_breaks.py` |
| A budget is too low | nothing runs, Decide shows the reason, an admin asks to raise it and approves, the job continues | now: event `policy.block`, and the Decide item; approver | smoke, unit test |
| The stack goes down | jobs, Decide items, and the signed chain survive; held jobs complete after approval | to build: nothing tells a person the stack is down; only `docker compose ps` shows it; operator | `deploy/restart_check.sh` |
| Buzz is stopped or hung when a yes is given | 503 to the approver, the send is held again with a note, and it goes exactly once when Buzz is back | now: the 503, the note on the Decide item, and `admin.action` "unreachable, held again"; approver and admin. The slice stays healthy in Docker | `deploy/outage_check.sh`, `tests/test_outage.py` |
| Buzz drops between the checker's two reads of a send that arrived | the job can end as replan although the message is there; "run it again" would send it twice | now: event `verify.fail`; admin | open, not tested |
| The ledger volume is lost but PostgreSQL is kept | the set-up is held again; on a yes a refused create is recorded and the members are added; not tested | to build: no alarm for a new, empty Ledger on a used relay; operator | open |
| Nobody approves the group set-up | the group does not exist; a job's send is refused by the relay and held again | now: the set-up item stays in Decide; approver | first smoke run of an earlier cell: 503, not a channel member |
| A person without the right tries to approve or deny | refused, nothing moves | now: one signed `policy.block` naming the person and the item; admin | `deploy/staging/refusal_check.py`, `tests/test_refusals.py` |

## 3a. The two access changes and the gate

Setting up a desktop's Buzz group and changing a desktop budget are effects of kind `access`
(`Slice.set_up_group`, `Slice.set_budget`). Asking creates one Decide item and changes nothing. Only a
person who may approve an access change on that desktop (owner, admin, or delegated admin) can say yes,
once; the yes is bound to a digest of the exact plan or amount, then spent. Each step is in the signed
Ledger. The same admin who asks may approve: a second person is not required (open). At start the slice
asks for the group set-up in the name of the workspace admin `ada`; on a new stack it waits for her yes.
`deploy/smoke.sh` gives that yes with the staging password; on the server a person gives it.

Live, `deploy/staging/gate_check.py` inside the stack (first smoke run of a fresh stack):

| What | Result |
|---|---|
| Relay channels in PostgreSQL | 0 before any yes, 2 after the two approvals |
| Members of each desktop's group | 0 before, 5 after one yes |
| Tries refused, then accepted | 22 refused, 10 accepted (each accepted yes refused when repeated) |
| Same desktop, no right | `mo` (member who did not ask) and `vic` (viewer): approve and deny refused on the start and the send; with `lena`, also on the access changes |
| 80 percent warning | desktop budget 2.50, spent 2: one `budget.warn` with used=0.80, signed in the Ledger, and on the Decide item `Budget warning: 80 percent used`; none at 50 percent |
| Second run, same stack | 14 refused, 8 accepted; no second group set-up |

The warning is shown in the `/state` Decide item and `warnings`; the browser page was not checked for it.
Planted breaks, without Docker (`plants.py` beside the master): 6 of 6 fail a test.

## 4. Tests

- One command against a running stack: `sh deploy/smoke.sh NAME`. Result here: **38 passed, 0 failed,
  0 skipped** (the 36 of E0105 and one refusal check per desktop: 20 refused tries, 20 signed refusals).
  It needs only `sh` and `docker` on the host, so it is the same command on the Mac; **the Mac run has not
  been done**.
- Outage: `sh deploy/outage_check.sh NAME` after a smoke run. Result here: **5 passed, 0 failed**. Buzz is
  stopped for Plant and frozen (`docker compose pause`) for Finance; two yeses on each while it is away give
  503 and a new held item; the relay gets nothing until it is back, then exactly one message per job.
  Stopped: 503 after 3 to 5 s. Frozen: after 16 s, and that desktop's calls wait meanwhile.
- Two jobs at once: lena on Plant and pete on Finance; each is refused (403) on the other's state, Ledger
  feed, Decide items, and approvals; both finish.
- An agent joins LiveKit 1.14.1 with its own token (101 and listed as `agent:plant:yield-analyst`); a changed
  signature and a wrong secret get 401. No audio or video is sent.
- Restart: `sh deploy/restart_check.sh NAME`.

| Desktop | Before down | After up | After approval |
|---|---|---|---|
| plant | 1 job held, 1 open, 53 entries, 0 messages | 1 held, 1 open, 54 entries, 0 | 1 done, 0 open, 68 entries, 1 |
| finance | 1 job held, 1 open, 53 entries, 0 messages | 1 held, 1 open, 54 entries, 0 | 1 done, 0 open, 68 entries, 1 |

  A verifying chain alone is not proof (E0099: an older copy still verifies). So the restart check keeps an
  anchor on the host, outside every volume: the entry count and digest of each Ledger, and a sign-in token.
  After up, the old history is an unchanged prefix and the old token is still accepted. The one extra entry
  after up records the restore.
- Full test files on this tree: 718 passed, 10 skipped, 0 failed (728 collected, run in three parts). `test.sh`, which also plants a break per contract, was not run
  here. Live planted breaks from E0094 were not rerun. E0104's live role check (120 attempts) is not in this
  tree; its no-Docker test `tests/test_roles.py` is, and the live refusal check covers the same people.

## 5. Cost, build plan, and open items

- {N} designs, {BUILT} built and {PLANNED} planned interfaces, {FAILS} failure modes ({TESTED} with an existing test,
  {TODO} still to write), about {LINES} lines still to build (estimates, not measured; a line can serve more
  than one design). Licence fee for AURORA code: none. Price per model run: not measured.
- Test plan for the build, per service: contract tests first, then each `todo` test written failing before
  its code, then the same tests against the real part in staging, then on the server.
- Not real yet: NOCA sandboxes, AgentVerse projects, the model, mail, tool hands, the firewall, the witness.
- Open: the Mac run; the same admin may ask and approve an access change; most failure modes have no live signal yet (section 5b); a signed-in person can add
  refusal entries to another desktop's Ledger without limit; unsigned callers are not recorded; Buzz signing is plain Python and not constant time;
  `core.cloud_model` is not routed through `model.Model`; drafting is still a template; an outsider's Buzz
  query returns an empty list, not a refusal; one Ledger per desktop, not the one Work Ledger the
  architecture names, so a workspace-wide setting is not shared between engines; the worker jail does not
  run in the alpine image (E0088), which matters only when a worker runs code; buzz relay membership is
  not required and the agent add policy is not set to owner_only (E0096).

## 5a. Where entries disagreed

- E0105 is the base. Folded in since: the detection column of E0100 (with its faster slice health check,
  timeout raised to 30 s), and the no-Docker role test of E0104. E0104 counted no Ledger entry on a refused
  try as correct; now each refused try writes exactly one.

- E0091 names the AURORA service `aurora` and tests a fixture; E0092 names it `slice` and runs the real
  images. Kept E0092's stack, because it was run with the real parts, and E0091's checks, pointed at it.
- E0092 says the slice keeps Buzz in memory and calls neither LiveKit nor the model. Replaced here by the
  live runs above.
- E0090 (rejected) and E0093 both write the designs. Kept E0093: accepted, and its list comes from the
  architecture document.
- E0088 found no model adapter. `aurora_slice/model.py` adds one; the AgentVerse adapter gap stays.

- E0095 to E0098 solve, in separate copies, what E0094 already solves: agent token (`meeting.py`, not
  `livekit_token.py`), real Buzz transport (`buzz_live.py`, not `buzz_relay.py`), one engine per desktop
  (in `slice_service.py`, not `workspace.py`). Kept E0094's files, which its restart and two-desktop checks
  cover. Carried in from them: the same-desktop colleague and viewer who may not approve (E0097, E0098).
  Their own counts (E0097 87 of 87 checks; E0098 8 of 8 and 11 of 11) are for their code, not this tree.
- E0099 keeps Keycloak's data on a volume and an anchor outside the Ledger; both are carried in. E0094 had
  neither, so a sign-in from before a restart was refused there.
