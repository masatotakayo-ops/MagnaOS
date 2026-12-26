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

- 40 designs, 112 built and 90 planned interfaces, 135 failure modes (61 with an existing test,
  74 still to write), about 26870 lines still to build (estimates, not measured; a line can serve more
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


## 6. Designs per service and adapter (L1)

Each row is `specs/<name>/design.md`, in the Spec Kit plan template, with interfaces, data, failure modes,
cost, and test plan. Built and planned count interfaces. Tested and todo count failure modes that cite
an existing test or name one to write. Lines is the estimate of product code and tests still to build.

| Name | What it does | Built | Planned | Tested | Todo | Lines |
|---|---|---|---|---|---|---|
| admin-center | One console on Keycloak, Buzz memberships, AgentVerse grants, and settings. | 3 | 3 | 1 | 2 | 1200 |
| agentverse | Base platform through cloudd's HTTP API, behind the front gate. | 4 | 1 | 3 | 1 | 300 |
| airgap | One admin switch; no outside call; the change is in the Ledger. | 2 | 2 | 2 | 1 | 250 |
| artifacts | Every version in the project's git, large files in storage, every change signed; class follows data. | 2 | 3 | 2 | 1 | 600 |
| ask | One place to ask; every screen action has a sentence. | 5 | 2 | 2 | 1 | 600 |
| autonomy | Trust per agent and routine: Propose, Act with review, Act and report. | 1 | 3 | 1 | 2 | 200 |
| budgets | Money and request limits per job and desktop, on AgentVerse's spend record. | 4 | 2 | 4 | 1 | 250 |
| buzz | People and groups; AURORA adds labels and clearances from outside. | 4 | 1 | 4 | 1 | 700 |
| calendar | Two way sync with Outlook and Google; Find a time across people and agents. | 1 | 3 | 0 | 3 | 800 |
| compliance | Retention, legal holds, eDiscovery export, recording consent, and audit export. | 1 | 3 | 0 | 3 | 700 |
| decide | One queue of everything waiting on a person, with evidence, who may approve, and an undo window. | 5 | 4 | 3 | 1 | 350 |
| events | A closed catalog of events; the interface plays them. | 3 | 1 | 2 | 1 | 150 |
| evolve | Notices repeated work, proposes routines, and keeps a changed prompt only if it beats the current one. | 1 | 3 | 0 | 3 | 700 |
| freefall | The user's own computer, one visible step per gate decision. | 3 | 2 | 2 | 1 | 500 |
| hover | Hover's guard as a second opinion that may only tighten. | 2 | 1 | 2 | 1 | 120 |
| identity | Keycloak token to Principal; deny by default in front of AgentVerse. | 4 | 3 | 2 | 2 | 300 |
| inbox | Messages from Outlook, Gmail, Teams, Zoom, Webex, and Buzz in one list, sorted by an agent. | 2 | 3 | 1 | 2 | 900 |
| interface | AgentVerse's Svelte desktop restyled to the mockup, packaged in Tauri; no business logic. | 2 | 2 | 1 | 2 | 6000 |
| job | The one unit of work. State changes are events; only the checker closes a job. | 6 | 2 | 2 | 1 | 250 |
| keycloak | Sign-in broker and directory through the Admin REST API. | 2 | 1 | 1 | 2 | 250 |
| ledger | Signed, hash-chained record of every step; the single source for Activity, Decide, and audit. | 5 | 3 | 3 | 1 | 300 |
| livekit | Meetings and huddles over the RoomService API. | 4 | 2 | 1 | 2 | 700 |
| livekit-agents | Agents that attend meetings, take notes, and answer. | 2 | 2 | 1 | 2 | 800 |
| model-gate | The one way to a model. The model is one setting: stand-in here, Ollama on the Mac, server models later. | 3 | 2 | 2 | 1 | 250 |
| nemo | Input screening before text reaches an agent. | 2 | 1 | 2 | 1 | 150 |
| noca | Screen worker driven by its command line; its events become AURORA events. | 6 | 1 | 3 | 1 | 250 |
| openshell | Sandbox lifecycle over the gateway's gRPC service. | 2 | 1 | 1 | 2 | 250 |
| operability | Maps each installed app to callable actions, tests each by asking, and scores coverage. | 2 | 4 | 0 | 3 | 1500 |
| passwords | Model and app keys; agents never see them; the gate adds them to requests. | 1 | 2 | 1 | 2 | 400 |
| safety-gate | Every effect passes one verdict: allow, hold, or block. The stricter opinion wins; approvals are single use. | 5 | 2 | 3 | 1 | 300 |
| search | One index that returns only what the asker is cleared to see. | 2 | 2 | 0 | 3 | 500 |
| settings | One place for every setting, written through to the part that owns it, with undo. | 5 | 2 | 4 | 0 | 500 |
| setup-wizard | One wizard, 15 steps for a company and 14 for one person; each step can be skipped, resumed, or asked. | 1 | 3 | 0 | 3 | 700 |
| skyfall | Offline Mac agent through its nine MCP tools. | 3 | 1 | 1 | 2 | 250 |
| tauri | Desktop shell with the least permissions. | 3 | 1 | 1 | 2 | 200 |
| teach | Records a task, makes a routine, and replays it sealed before it may run. | 1 | 3 | 0 | 3 | 700 |
| teams | AURORA complements Microsoft Teams through official interfaces. | 1 | 4 | 0 | 4 | 1500 |
| webex | AURORA complements Cisco Webex through official interfaces. | 1 | 4 | 0 | 4 | 1100 |
| worker-port | One door to any screen worker, so NOCA or the stand-in can be swapped with no core change. | 5 | 1 | 3 | 1 | 200 |
| zoom | AURORA complements Zoom through official interfaces. | 1 | 4 | 0 | 4 | 1200 |
| **Total (40)** | | 112 | 90 | 61 | 74 | 26870 |

## 7. Stand-ins (L4)

| Stand-in for | Stand-in now | Adapter | Plan to replace it | Check | By | Blocker |
|---|---|---|---|---|---|---|
| NOCA agent with its sealed desktop | MockNoca | aurora_contracts/adapters/noca.py:NocaBridge | On the server, write a factory make(folder, story) that runs noca-agent (pinned 0807956) and returns its JSON envelope; set AURORA_WORKER_FACTORY=module:name. No slice file changes. | add the factory to WORKERS in tests/test_worker_port.py and run pytest on it; tools/noca_live.py MASTER | G6 | server with KVM and GPU; 26 slice tests still read the stand-in's own fields (E0086) |
| a second worker of another shape (test double) | TicketWorker | aurora_contracts/adapters/noca.py:NocaBridge | Not replaced: it stays as a test double and is left out of the server image. | server image holds no AURORA_WORKER_FACTORY pointing at ticket_worker | G6 | none |
| the worker's file, payment, and access tools | MockHands | aurora_slice/desk.py:Desk | Give Desk a transport that writes through the AgentVerse file API with safe_path; payments and access changes stay lists until a connector is chosen. | pytest tests/test_hands.py against the new transport | G6 | no payment connector is decided |
| an OpenShell sandbox | Linux namespaces | aurora_slice/hands.py:run | Staging: the slice container needs util-linux, /usr/bin/python3, and CAP_SYS_ADMIN. Server: pass hands.run a jail that execs in OpenShell through contracts openshell.py. | sh jail.sh (staging); pytest tests/test_hands.py with the OpenShell jail (server) | staging G4, OpenShell G6 | OpenShell not run; CAP_SYS_ADMIN on the slice container is a wide grant |
| AgentVerse projects as Incus containers | a folder world/project | aurora_contracts/adapters/agentverse.py:AgentVerse | Route project file and lifecycle calls through the AgentVerse adapter to a cloudd built from the pinned commit, behind the deny-by-default front. | pytest tests/test_front.py, then the same requests against cloudd | G6 | server with Incus; the slice does not call this adapter yet |
| a cloud model | deploy/staging/model.py (fixed text); core.cloud_model still calls urllib | aurora_slice/model.py:Model | Set AURORA_MODEL_URL to Ollama (Mac) or the AgentVerse llm gate (server); route core.cloud_model through model.Model. | tests/test_staging.py: refused for classified data and while air-gapped | G5 routing, G6 server | core.cloud_model is not yet routed through the adapter |
| the local language model | a fixed text template and a one-pattern command grammar | aurora_slice/model.py:Model | Server: the worker drafts with NOCA's model router; Ask calls model.Model. | run story.json with Ollama and compare the held bytes with the approved bytes | G5 | drafting is still a fixed template; only /model/ask calls the adapter |
| a Buzz relay | MockBuzz in unit tests; staging signs real events (buzz_live.LiveBuzz) | aurora_contracts/adapters/buzz.py:Buzz | Done in staging. Server: sign in a separate process with a vetted library, and set the group up through Buzz.call with the gate. | deploy/smoke.sh: the message is read back from the relay | done in G4 staging; hardening G6 | plain Python signing is not constant time |
| a mail server | a list in memory | aurora_slice/mail.py:Mail | Give Mail an SMTP transport set by one address; staging keeps a capture sink so nothing leaves. | send one approved draft and compare bytes at the sink | G6 | mail provider not decided |
| a Keycloak realm issuing tokens | MockRealm | aurora_contracts/identity.py:load_jwks | Done in staging (realm import, desktop claim). Server: production mode, pins read from a file the owner wrote. | deploy/smoke.sh: up_check.py signs in and refuses a changed signature | done in G4 staging; production G6 | staging runs Keycloak in development mode with keys pinned at start |
| a network firewall | a Python audit hook | aurora_slice/egress.py:fence | Server: host firewall rules deny outbound while air-gapped; the hook stays as the recorder. Staging: an internal compose network. | a non-Python program fails to reach an outside address | G6 | firewall rules not written |
| a head witness on another machine | a file in the same user account | aurora_slice/witness.py:Witness | Run the witness on a second machine or account and give the slice its address. | pytest tests/test_witness.py against the remote witness; the slice user cannot write its file | G6 | second machine not named; one invented entry still passes (E0086) |

Adopted parts with nothing, or only part, connected in the slice:

- LiveKit: aurora_slice/meeting.py:agent_token (join token only); aurora_contracts/adapters/livekit.py:LiveKit room calls not wired
- Freefall: aurora_contracts/adapters/freefall.py:Freefall
- Hover: aurora_contracts/adapters/hover.py:Hover
- NeMo Guardrails: aurora_contracts/adapters/nemo.py
- Tauri: aurora_contracts/adapters/tauri.py:Tauri
- Store apps (978): no adapter
- Private Discuss: no adapter
