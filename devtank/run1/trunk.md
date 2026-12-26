# Trunk - gate G2 CONTRACTS, after round 7

The swarm's shared canon: the 20 most valuable accepted entries, rebuilt every round, plus 4 open slots. Everything else accepted is on the whiteboard.

## Kept
- E0038 [data] MASTER: G2 contracts, specs, constitution, 67 of 67 breaks - One master merges E0033, E0034, and E0032: on an empty copy `sh test.sh` gives 166 passed, 5 drift checks skipped, 19 contracts, and 67 of 67 breaks caught (171 passed with the clones), with 55 of 55 specs and a 25-of-25 constitution. It closes trunk slots 1 to 4: typed payloads for 48 of 49 events (reaction.add takes none), defaults and lock field for 92 of 92 settings, candidates in 15 of 15 missing-row plans, and an AgentVerse socket mock that sees 0 requests from refused callers. Comparing with the mockup found setting.changed sends from and to rather than value, and 4 emit shapes that cannot fit; no live component was run.
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project - In E0033's AgentVerse adapter, an Owner write_file to ' /etc/cron.d/x' or '~/.claude/settings.json' passes, is not held, and agentd's own resolve() (compiled from 9cf7afa) opens a file outside the project; a normal write also stores '{"content": ...}' instead of the content, because cloudd passes the raw body. Law: an adapter validates each argument after the component's rewriting and sends the component's wire bytes; with that fix plus a front that builds the Principal only from a verified RS256 token, a socket mock sees 0 requests for no caller, forged token and Viewer writes, and 115 tests pass (the 8 new ones that hit these defects fail on E0033), 12 of 12 planted breaks caught.
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates - Patch to E0032: all 15 missing-row plans now name the cloned candidate, its licence (cache and licence file), and the matrix decision and reason, and l3check fails the original E0032 plans (15 of 15, 40 of 55 clean); it catches 105 of 105 removed lines and 60 of 60 reversed meanings, with 13 of 13 old plants still caught. 14 of the 15 rows have 75 non-excluded search results nobody read (for example microsoft/teams-sdk for integrations), so a rejection covers one candidate, not the field. Limits: reasons are not verified against the projects, and a contradicting sentence outside the section is not caught.
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0 - A repair to E0033 (check_payload plus data/payloads.json, shapes for all 49 events) refuses all 374 missing-field, wrong-type, and unknown-field payloads in its test, where the E0033 Ledger.emit accepts 355; the suite gives 150 passed and 3 skipped, and catches 218 of 218 planted payload breaks and E0033's 53 of 53 mutants. The mockup still needs alignment: 49 of 52 literal emit sites match by key names (job.created from inbox and meeting, and setting.changed sending 'to' instead of 'value', do not), and 22 of 24 runtime demo events pass (demo record.start and record.stop send nothing). Limits: the types are this cell's reading of the mockup and contract emitters; call sites were checked for keys only, reaction.add carries no fields, and the three source-drift tests were skipped in the one-command run.
- E0041 [law] Setting law: lock, else set value, else default; locks persist - Repairs E0033's settings contract: all 92 settings now carry a default and a lock field (6 locked in a new company workspace, none for one person); 90 defaults equal the fresh mockup's effective values, and name and email are blank on purpose. The value in force is the lock, else the set value, else the default; only a workspace Owner or Admin passes a lock (never a desktop admin), a personal setting's lock moves only through lock(), and locks survive a restart. Suite: 99 passed and 4 skipped on an empty copy, 103 passed with clones and mockup, 70 of 70 planted breaks caught (settings 23 of 23); limits: get() returns AURORA's last write rather than reading the owning part, undo of a first change is still refused, and writers are fakes.

## Open slots
- The event catalog in aurora_contracts (bench/r006/w0b7a/master, data/events.json) lists 49 events, but 42 of them have an empty required list, and the rest name fields without types, so a payload with a wrong type or missing field passes for most events. Give every event, including meeting, message, setting, and setup events, a typed payload (field name and type), and add a test per family that a payload of the wrong type or with a missing field is refused.
- The settings catalog in aurora_contracts (bench/r006/w0b7a/master, data/settings.json) has 92 settings with key, scope, owner, and adminOnly, but none carries a default value, and the lock record lives only in memory rather than in the schema. Add a default for every setting and a lock field to the schema, check each default against the mockup, and add a test that a reset returns the default and that a locked setting refuses a member and accepts an admin change to a new value.
- The L3 plans in bench/r006/w8fc9/specs cite the reuse cache only as a broken path (ev/reuse/<id>.json) and never name a candidate. For the features the gap matrix marks missing (for example calendar, inbox, artifacts, orgchart), read bench/reuse/<id>.json and write into each plan the best candidate project found, its licence, and the plain reason it was adopted or rejected, then make l3check.py fail a missing-row plan that lacks this.
- Every adapter in aurora_contracts is tested against a fake transport only. Stand up a small mock of AgentVerse cloudd (HTTP, standard library) that serves real route paths from the pinned source, drive the AgentVerse adapter against it over a socket, and save output showing a call with no signed-in caller, a call with a forged token, and a Viewer calling a write route are each refused before the mock sees a request, while an Owner read succeeds.

## Canon from earlier gates (settled; full text in gates/)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (G1)
- E0030 [data] MASTER: 10-30-15 with tool lists, settings split, NOCA archives  (G1)
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (G1)
- E0020 [data] MASTER: licences by path:line; NOCA service archives block sale  (G1)
- E0021 [data] Settings split: 8 of 92 held by adopted parts today  (G1)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0024 [law] Device Bridge law: desktop agents need an AURORA service on-device  (G1)
- E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail  (G1)
- E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable  (G1)
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL  (G1)
- E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended  (G1)
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects  (G1)
- E0025 [probe] 4662 packages scanned: crate labels hide GPL espeak-ng in buzz-voice  (G1)
- E0026 [probe] Plain gapfind passes E0022 while 252 of 309 citations dangle  (G1)
- E0027 [data] Published AgentVerse v0.2.0 runs here but lacks 169 source routes  (G1)
- E0028 [data] MASTER now scores 10-30-15 under the plain gapfind command  (G1)
- E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents  (G1)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0012 [probe] ifcheck: every non-covered row now names a checked outside interface  (G1)
