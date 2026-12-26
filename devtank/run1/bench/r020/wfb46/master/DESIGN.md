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

| What breaks | What happens | Proof |
|---|---|---|
| A new process forgets which relay key is which agent | the job goes to replan; found by the first restart run and fixed | `tests/test_staging.py`, `live_breaks.py` |
| A budget is too low | nothing runs, Decide shows the reason, an admin asks to raise it and approves, the job continues | smoke, unit test |
| The stack goes down | jobs, Decide items, and the signed chain survive; held jobs complete after approval | `deploy/restart_check.sh` |
| The relay is down during a send | the unused approval is dropped, the send is held again with a new Decide item (503 to the caller), and it completes once when the relay is back | `deploy/outage_check.sh` on the real relay; `test_desktops.py` also covers a message that lands while its answer is lost (stand-in relay) |
| The ledger volume is lost but PostgreSQL is kept | the set-up is held again; on a yes a refused create is recorded and the members are added; not tested | open |
| Nobody approves the group set-up | the group does not exist; a job's send is refused by the relay and held again |
| No admin of a desktop has visited it yet | no set-up is asked for; the send is held again until an admin opens the desktop and says yes | not tested live | first smoke run of this cell before its check was fixed: 503, not a channel member |

## 3a. The two access changes and the gate

Setting up a desktop's Buzz group and changing a desktop budget are effects of kind `access`
(`Slice.set_up_group`, `Slice.set_budget`). Asking creates one Decide item and changes nothing. Only a
person who may approve an access change on that desktop (owner, admin, or delegated admin) can say yes,
once; the yes is bound to a digest of the exact plan or amount, then spent. Each step is in the signed
Ledger. The same admin who asks may approve: a second person is not required (open). The first time an
admin of a desktop comes by, the slice asks for the group set-up in their name and waits for their yes.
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

## 3b. Desktops are a list

`aurora_slice/desktops.py` holds no desktop names. A group desktop exists because a verified token names
its realm group (lower case letters, digits, and `_`; a hyphen is not allowed, because a meeting room is
named `<desktop>-<name>`). It gets its own engine, signed Ledger, Decide, and Buzz identities on first
use, and is opened again after a restart from its folder. A story file in `config/` may name it;
otherwise `story_default.json` is used. Every Owner, Admin, and Member also has one `personal` desktop
and is its admin. Its key is made from the Keycloak subject, the prefix `p_` is reserved, and no other
person, the workspace Admin included, resolves to it (on the server, someone who controls Keycloak or
the disk still can). `deploy/desktop_check.sh` runs three jobs at once, then makes a fourth group and
person in the running Keycloak and runs four.

## 4. Tests

- One command against a running stack: `sh deploy/smoke.sh NAME`. Result here, one run on a fresh stack:
  **44 passed, 0 failed, 0 skipped** (the 36 of round 18, 5 desktop checks, and 3 relay outage checks).
  A second smoke run on the same stack was not done for this tree; the desktop check was run twice on one
  stack, before and after the restart check. It needs only `sh` and `docker` on the host, so it
  is the same command on the Mac; **the Mac run has not been done**.
- Two jobs at once: lena on Plant and pete on Finance; each is refused (403) on the other's state, Ledger
  feed, Decide items, and approvals; both finish.
- An agent joins LiveKit 1.14.1 with its own token (101 and listed as `agent:plant:yield-analyst`); a changed
  signature and a wrong secret get 401. No audio or video is sent.
- Restart: `sh deploy/restart_check.sh NAME`.

| Desktop | Before down | After up | After approval |
|---|---|---|---|
| plant | 3 jobs (1 held), 1 open, 133 entries, 2 messages | 3 (1 held), 1 open, 134 entries, 2 | 3 done, 0 open, 147 entries, 3 |
| finance | 3 jobs (1 held), 1 open, 133 entries, 2 messages | 3 (1 held), 1 open, 134 entries, 2 | 3 done, 0 open, 147 entries, 3 |

  A verifying chain alone is not proof (E0099: an older copy still verifies). So the restart check keeps an
  anchor on the host, outside every volume: the entry count and digest of each Ledger, and a sign-in token.
  After up, the old history is an unchanged prefix and the old token is still accepted. The one extra entry
  after up records the restore.
- Full test files on this tree, in three parts: 712 passed, 10 skipped, 0 failed, in four parts (324, 282, 14, and 92).
  `test.sh`, which also plants a break per contract, was not run here. Live planted breaks from E0094
  (6 of 6) were not rerun on this tree.

## 5. Cost, build plan, and open items

- 40 designs, 115 built and 90 planned interfaces, 146 failure modes (70 with an existing test,
  76 still to write), about 26870 lines still to build (estimates, not measured; a line can serve more
  than one design). Licence fee for AURORA code: none. Price per model run: not measured.
- Test plan for the build, per service: contract tests first, then each `todo` test written failing before
  its code, then the same tests against the real part in staging, then on the server.
- Not real yet: NOCA sandboxes, AgentVerse projects, the model, mail, tool hands, the firewall, the witness.
- Open: the Mac run; the same admin may ask and approve an access change; Buzz signing is plain Python and not constant time;
  `core.cloud_model` is not routed through `model.Model`; drafting is still a template; an outsider's Buzz
  query returns an empty list, not a refusal; one Ledger per desktop, not the one Work Ledger the
  architecture names, so a workspace-wide setting is not shared between engines; the worker jail does not
  run in the alpine image (E0088), which matters only when a worker runs code; buzz relay membership is
  not required and the agent add policy is not set to owner_only (E0096). Every refused approve or deny by
  a signed-in person is one signed policy.block entry, with no rate limit yet (owner decision: how many
  refusals a minute are kept one by one before they are counted into one entry. It is needed: on the
  live stack one Viewer made 12 to 17 kept entries a second, 410 bytes each, and the health check went from
  5.4 s at 559 entries to 10.0 to 12.5 s at about 2,000; at that slope it passes its 30 s limit after some
  thousands of tries, which is an estimate and was not run). An agent's media join is
  one meeting.join entry from LiveKit's signed webhook; people's joins and meeting.end are not recorded, and
  a join while the slice is down past LiveKit's retries is lost. A person who joins a desktop after its group was
  set up is not added to the group. Meeting rooms of a personal desktop are named by its key.

## 5a. Where entries disagreed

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

## 5b. How a failure is noticed while running

Every failure-mode table has a `Detected by` column, and the design test refuses a row without one.
**146 of 146 rows name a detection.** Only **56 have a signal today**; 7 are noticed only by a check run
at build time, and 83 are still to build. Of the 56 today: 34 refusals (only the caller learns of it),
17 events in the Ledger feed, 3 start refusals, and 2 health checks. No signal is pushed to an
operator: a health state is seen only by someone who asks Docker.

Carried from E0100, measured on the round 17 tree and not rerun here: `fire.py` ran each row's test under a tracer: the named signal fired in 40 of 41 rows.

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
| budgets | Money and request limits per job and desktop, on AgentVerse's spend record. | 4 | 2 | 5 | 1 | 250 |
| buzz | People and groups; AURORA adds labels and clearances from outside. | 5 | 1 | 8 | 1 | 700 |
| calendar | Two way sync with Outlook and Google; Find a time across people and agents. | 1 | 3 | 0 | 3 | 800 |
| compliance | Retention, legal holds, eDiscovery export, recording consent, and audit export. | 1 | 3 | 0 | 3 | 700 |
| decide | One queue of everything waiting on a person, with evidence, who may approve, and an undo window. | 5 | 4 | 4 | 2 | 350 |
| events | A closed catalog of events; the interface plays them. | 3 | 1 | 2 | 1 | 150 |
| evolve | Notices repeated work, proposes routines, and keeps a changed prompt only if it beats the current one. | 1 | 3 | 0 | 3 | 700 |
| freefall | The user's own computer, one visible step per gate decision. | 3 | 2 | 2 | 1 | 500 |
| hover | Hover's guard as a second opinion that may only tighten. | 2 | 1 | 2 | 1 | 120 |
| identity | Keycloak token to Principal; deny by default in front of AgentVerse. | 4 | 3 | 2 | 2 | 300 |
| inbox | Messages from Outlook, Gmail, Teams, Zoom, Webex, and Buzz in one list, sorted by an agent. | 2 | 3 | 1 | 2 | 900 |
| interface | AgentVerse's Svelte desktop restyled to the mockup, packaged in Tauri; no business logic. | 2 | 2 | 1 | 2 | 6000 |
| job | The one unit of work. State changes are events; only the checker closes a job. | 6 | 2 | 2 | 1 | 250 |
| keycloak | Sign-in broker and directory through the Admin REST API. | 2 | 1 | 2 | 2 | 250 |
| ledger | Signed, hash-chained record of every step; the single source for Activity, Decide, and audit. | 5 | 3 | 3 | 1 | 300 |
| livekit | Meetings and huddles over the RoomService API. | 6 | 2 | 3 | 3 | 700 |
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
| **Total (40)** | | 115 | 90 | 70 | 76 | 26870 |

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
| a Buzz relay | MockBuzz in unit tests; staging signs real events (buzz_live.LiveBuzz) | aurora_contracts/adapters/buzz.py:Buzz | Done in staging. Server: sign in a separate process with a vetted library, and keep the group set-up as one held access change (done in staging). | deploy/smoke.sh: the message is read back from the relay | done in G4 staging; hardening G6 | plain Python signing is not constant time |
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
