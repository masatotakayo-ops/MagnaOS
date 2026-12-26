# Gate G4 DESIGN - FAILED

Sealed checks passed: 4 of 8. Round 18. 2026-12-26 20:44

# Examiner report: gate G4 DESIGN

Artifact judged: E0105, `bench/r018/wec74/master/DESIGN.md` and its tree. Everything was run on a copy at `/tmp/g4exam/master`, compose project `g4exam`, one stack at a time, and ended with `down -v` (0 containers and 0 volumes left). My own probe is `/tmp/g4exam/master/deploy/staging/exam.py`. It runs inside the slice container and reuses the helpers in `live_check.py` for sign-in and calls.

## Sealed checks

- S1: FAIL. I chose the staging failure table in DESIGN.md section 3 and triggered "The relay is down during a send", which the design says ends with "the approval is dropped and the send is held again". I held job J9 at its send, stopped `g4exam-buzz-1`, and approved. The call returned 503 (`urlopen error [Errno -5]`). The job then stayed `running` with 0 open Decide items, and nothing held it again. The cause is in the code: `buzz_live.post` raises `URLError`, which is an OSError, and `core.py` lines 546 to 559 catch only `ConnectionError`. The read before the send also sits outside the try. For the record, the Ledger fallback does match its design. I changed the actor on line 5 of the plant `ledger.jsonl`: the health command failed ("entry 4: bad signature", rc 1), and the restarted slice refused to open the Ledger and exited 1. The chosen design still does not match the code.
- S2: PASS. From an empty project, `sh deploy/up.sh g4exam` brought up 8 of 8 services healthy in 33 s. After `docker compose down -v` (0 volumes left), a second up again gave 8 of 8 healthy in 33 s. `smoke.sh` gave 36 passed, 0 failed, 0 skipped.
- S3: PASS. Through the Keycloak admin API I made 4 new users: xfin (finance, Member), xfinadm (finance, Admin), xplant (plant, Member), and xplantadm (plant, Admin). Their tokens carry `aurora_desktops` [finance] or [plant]. xfin asked for a Finance job (J2). Both plant users got 403 "not on desktop finance" on read, on approving the start through /decide and /say, and on approving the send: 6 refusals, with the job and the event count (30) unchanged. xfin approved the start (200), xfinadm approved the send (200), and J2 ended done with 1 matching message.
- S4: PASS. I read 5 kind-9 events back from the relay's plant-leads private stream. I recomputed each event's NIP-01 id myself and checked its BIP-340 signature with my own verifier. All 5 are id_ok and sig_ok, and every one is signed by the agent key `yield-analyst` for the plant namespace, not by `aurora-service` or `checker`. The plant Ledger holds 5 `admin.action post buzz plant-leads` entries and 5 `verify.pass` entries, one per message, with the approved digest in evidence. The Ledger does not store the event id of the newest message. It records each post.
- S5: FAIL. The agent token from `/meeting/token` joined LiveKit v1.14.1 over a real signal WebSocket: 101, listed as `agent:plant:yield-analyst`. But no `meeting.join` event appeared in the /state event stream, and the string is in neither the plant Ledger file nor the slice code. `meeting.join` exists only in the catalog `aurora_contracts/data/events.json`. The join is not recorded.
- S6: FAIL. The stack has two desktops only: STORIES in `slice_service.py` is {plant, finance}, and the realm has 2 groups. A request for desktop `personal` gets 403, so three jobs on three desktops at once cannot be run. Two jobs on two desktops do work: the smoke two-desktop check passes, and so does my Finance run in S3.
- S7: PASS. I set the budget to 0 and started J6. The approval was refused with 409 "desktop budget: cost 1, left 0; nothing was run", and the Decide item reads "Stopped by budget: desktop budget: cost 1, left 0. Nothing was run. An admin can raise it." An admin raised it to 1000 through the held change. The same J6 then went from queued to done after 2 approvals, with the job count at 6 before and after, so nothing restarted. In a separate warning run with the budget at 8.5 and 7 spent, the send item in Decide showed "Budget warning: 82 percent used", and `budget.warn` used 0.8235 is in the Ledger.
- S8: FAIL. J9 was held at its send with 8 relay messages. I stopped Buzz and approved: 503, and the job moved to `running` with no Decide item, so it was not held. I started Buzz again (healthy) and waited about 60 s. J9 stayed `running`, there were still 0 open items, the relay still had 8 messages, and nothing resumed. Only a restart of the slice container finished it, ending done with 9 relay messages (no duplicate). Not failing and not duplicating hold up, but held and then resumed when Buzz came back does not.

## Kill criteria

- A feature that no adopted component provides and that cannot be built from outside through public interfaces: not met. Nothing in this gate shows such a feature. The failures above are defects or work not yet built in AURORA services: the relay error handling, the `meeting.join` emit, and a third desktop. Each can be built from outside.
- AgentVerse OS cannot serve as the base at all: not met. G1 settled its licence and Linux route, and no G4 evidence changes that.

Passed 4 of 8: S2, S3, S4, and S7. The gate needs 6.

RESULT passed=4 total=8 killed=no
