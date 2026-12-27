# AURORA OS: design at gate G4

This is the one design document. It merges E0086 (slice and contracts), E0088 (stand-in register),
E0091 (smoke command), E0092 (staging stack), E0093 (designs per service), and E0094 (the last master),
and it carries in E0095 to E0099, then E0106, E0107, E0109, E0110, E0112, E0114, and E0115. It routes the two access changes
through the safety gate. Whether a second person must say yes to them is an open owner decision, so that
rule is behind one setting that is off.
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
| Buzz is stopped or hung when a yes is given | 503 to the approver, the send is held again with a note, and it goes exactly once when Buzz is back | now: the 503, the note on the Decide item, and `admin.action` "send failed"; approver and admin. The slice stays healthy in Docker | `deploy/outage_check.sh`, `tests/test_outage.py` |
| The checker loses one read back after a send, or the reply to a post is lost | read again, or held again; the next yes finds the message and does not post it twice | now: `admin.action` "send failed" when held again; admin | `tests/test_outage.py` (stand-in relay; not injected on the real one) |
| The ledger volume is lost but PostgreSQL is kept | the set-up is held again; on a yes a refused create is recorded and the members are added; not tested | to build: no alarm for a new, empty Ledger on a used relay; operator | open |
| The slice dies after a send and Buzz is stopped when it returns | the record is kept, and the next start with Buzz back reads the group and finishes the job; nothing is posted twice (E0114) | now: the 503 to a caller while Buzz is away; approver and admin | `deploy/verify_kill_check.sh`, `tests/test_verify_kill.py` |
| Nobody approves the group set-up | the group does not exist; a job's send is refused by the relay and held again | now: the set-up item stays in Decide; approver | first smoke run of an earlier cell: 503, not a channel member |
| A person without the right tries to approve or deny | refused, nothing moves | now: one signed `policy.block` naming the person and the item; admin | `deploy/staging/refusal_check.py`, `tests/test_refusals.py` |
| No admin of a desktop has visited it yet | no set-up is asked for; the send is held again until an admin opens the desktop and a yes is given | now: the held send item; approver | not tested live |
| Setting on: the asker tries to approve their own access change | refused on both doors, nothing moves | now: one signed `policy.block`; admin | `deploy/staging/gate_check.py`, `tests/test_second_person.py` |
| Setting on: a desktop has one admin and no Owner | its access changes wait for ever; only the asker's no is accepted | now: the item stays in Decide; approver | open decision, section 5 |

## 3a. The two access changes and the gate

Setting up a desktop's Buzz group and changing a desktop budget are effects of kind `access`
(`Slice.set_up_group`, `Slice.set_budget`). Asking creates one Decide item and changes nothing. Only a
person who may approve an access change on that desktop (owner, admin, or delegated admin) can say yes,
once; the yes is bound to a digest of the exact plan or amount, then spent. Each step is in the signed
Ledger. Whether the person who asked may say yes is one setting, `AURORA_SECOND_PERSON`, **off by
default** because the owner has not decided it (`needs_human.md`, decision register).

- Off (default): an admin approves their own access change with one yes in Decide.
- On (`AURORA_SECOND_PERSON=on`): the asker's own yes is refused (`permissions.may_approve`), so another admin
  or the Owner must say yes, and the asker may still deny. The Owner, and a person on their own personal
  desktop, are excepted.

It is read when the slice starts and holds for every desktop. It is a deployment setting in `deploy/.env`
(`deploy/up.sh` writes it once), not a Settings entry, so no admin can switch it off in the workspace to
approve their own change. It cannot yet be changed by asking; that waits for the decision. A value other
than `on`, `off`, or empty stops the start. `GET /workspace` shows the value in force. The first time an
admin of a desktop comes by, the slice asks for the group set-up in their name. `deploy/smoke.sh` reads the
setting: off, the admin `ada` says that yes; on, the second staging admin `bo` does.

Live, `deploy/staging/gate_check.py` inside the stack (first smoke run of a fresh stack, setting on):

| What | Result |
|---|---|
| Relay channels in PostgreSQL | 0 before any yes, 2 after the two approvals |
| Members of each desktop's group | 0 before, 5 after one yes |
| Tries refused, then accepted (people without the right) | 22 refused, 10 accepted (each accepted yes refused when repeated) |
| The asker's own yes, then a second admin's | 12 refused (`/decide` and `/say`, nothing moved), 6 accepted: 2 group set-ups and 4 budget changes |
| Same desktop, no right | `mo` (member who did not ask) and `vic` (viewer): approve and deny refused on the start and the send; with `lena`, also on the access changes |
| 80 percent warning | desktop budget 2.50, spent 2: one `budget.warn` with used=0.80, signed in the Ledger, and on the Decide item `Budget warning: 80 percent used`; none at 50 percent |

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

## 3c. One Work Ledger over one chain per desktop

The Work Ledger of the workspace is a top chain (`aurora_slice/workspace.py`, folder `_workspace`) over
the desktop chains, not one chain filtered by desktop: each desktop engine replays its own whole chain as
its state and keeps its own lock. The top chain holds the settings that belong to no single desktop (their
one holder) and, per desktop, the entry count and digest of its chain, noted before a request is answered.
A desktop that is deleted, older, or rewritten behind that point is not opened and turns the health check
red; other desktops keep working. `GET /workspace`, or `show every desktop`, answers across the desktops
the caller may read, with the digests it anchors. `deploy/workspace_check.sh` shows this on the stack.

## 4. Tests

- One command against a running stack: `sh deploy/smoke.sh NAME`. Result here, on each of two fresh
  stacks: **48 passed, 0 failed, 0 skipped**. It needs only `sh` and `docker` on the host, so it is the same
  command on the Mac; **the Mac run has not been done**.
- Refusals: 20 refused approve and deny tries by people without the right give 20 signed `policy.block`
  entries (12 Plant, 8 Finance).
- Outage (part of smoke): Buzz stopped under a held send; two yeses get 503 and a new held item; after
  Buzz returns the relay goes up by exactly one message. A frozen relay was not rerun on this tree.
- Meeting join: `python3 deploy/join_live.py NAME` after smoke (Linux; needs Node Playwright on the host).
  Result on each stack: 9 passed, 0 failed. A token or a signal socket records nothing, a media join writes
  one signed `meeting.join`, a report signed with another secret gets 401, a redelivery adds nothing.
- Two jobs at once: lena on Plant and pete on Finance; each is refused (403) on the other's state, Ledger
  feed, Decide items, and approvals; both finish.
- An agent joins LiveKit 1.14.1 with its own token (101 and listed as `agent:plant:yield-analyst`); a changed
  signature and a wrong secret get 401. No audio or video is sent.
- Restart: `sh deploy/restart_check.sh NAME`.

| Desktop | Before down | After up | After approval |
|---|---|---|---|
| plant | 10 jobs (1 held), 1 open, 530 entries, 8 messages | 10 (1 held), 1 open, 531 entries, 8 | 10 done or cancelled, 0 open, 545 entries, 9 |
| finance | 5 jobs (1 held), 1 open, 203 entries, 3 messages | 5 (1 held), 1 open, 204 entries, 3 | 5 done or cancelled, 0 open, 218 entries, 4 |

  A verifying chain alone is not proof (E0099: an older copy still verifies). So the restart check keeps an
  anchor on the host, outside every volume: the entry count and digest of each Ledger, and a sign-in token.
  After up, the old history is an unchanged prefix and the old token is still accepted. The one extra entry
  after up records the restore.
- Full test files on this tree: 750 passed, 10 skipped, 0 failed (run in four parts: 271 and 10 skipped, 124, 67, and 288).
  Live on three fresh stacks (setting off twice, on once): smoke 57 passed, 0 failed, then the kill after send
  with Buzz stopped, the restart, and the media join (9 of 9) all passed. `test.sh`, which also plants a break per contract, was not run
  here. Live planted breaks of earlier rounds were not rerun.

## 5. Cost, build plan, and open items

- {N} designs, {BUILT} built and {PLANNED} planned interfaces, {FAILS} failure modes ({TESTED} with an existing test,
  {TODO} still to write), about {LINES} lines still to build (estimates, not measured; a line can serve more
  than one design). Licence fee for AURORA code: none. Price per model run: not measured.
- Test plan for the build, per service: contract tests first, then each `todo` test written failing before
  its code, then the same tests against the real part in staging, then on the server.
- Not real yet: NOCA sandboxes, AgentVerse projects, the model, mail, tool hands, the firewall, the witness.
- Open decision for the owner (in the register): **who may approve an access change?** Not decided, so the
  second-person rule is built but **off** (section 3a). Choices: (a) keep it off, any admin approves their
  own; (b) turn it on: a second admin or the Owner, except the Owner and one's own personal desktop; (c) on,
  but also let a sole admin approve their own; (d) second person only above a limit; (e) no exception for the
  Owner or for personal budgets. With it on, a new server needs an Owner or two admins per desktop, and the
  first group set-up, asked in the name of the admin who visits, cannot be approved by that admin.
- Open: the Mac run; most failure modes have no live signal yet (section 5b); a signed-in person can add
  refusal entries to another desktop's Ledger without limit (a rate limit is needed; not built); unsigned
  callers are not recorded; a join while the slice is down past LiveKit's retries is lost; people's joins
  and meeting end are not recorded; Buzz signing is plain Python and not constant time;
  `core.cloud_model` is not routed through `model.Model`; drafting is still a template; an outsider's Buzz
  query returns an empty list, not a refusal; the workspace chain anchors each desktop chain
  only up to its last request, and putting back both together is seen only by an anchor kept outside the
  server; a setting held in a desktop chain from before the workspace chain is not carried over, so set it
  again, air-gapped mode first; the witness folder (`AURORA_WITNESS`) still serves one chain only; settings
  changes no longer appear in a desktop's event feed; the worker jail does not
  run in the alpine image (E0088), which matters only when a worker runs code; buzz relay membership is
  not required and the agent add policy is not set to owner_only (E0096).  A person who joins a desktop after its group was
  set up is not added to the group. Meeting rooms of a personal desktop are named by its key.

## 5a. Where entries disagreed

- E0107 is the base. Folded in: the signed refusals of E0106, the meeting join of E0110, and from E0109 the
  read back before the job leaves running and the start during an outage. E0108 and E0107 both build the
  desktop list; E0107's `desktops.py` is kept (it refuses hyphenated group names, so one desktop cannot open
  another's rooms). The role test of E0104 is carried. E0104 counted no Ledger entry on a refused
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
