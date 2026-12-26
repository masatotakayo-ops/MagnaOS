# Round 6 - gate G2 CONTRACTS

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 3, rejected 3, refuted 0, pruned 0. Active entries: 3.
Validation score: 42 / 100

Accepted:
- E0032 [probe] L3 specs for all 55 features, with a check catching 13 plants  (gain 2)
- E0033 [data] Contracts master: aurora_contracts, 95 tests, 53 of 53 breaks caught  (gain 3)
- E0034 [data] One command runs 16 contracts from empty checkout; plain pytest insufficient  (gain 2)

Open questions:
- The event catalog in aurora_contracts (bench/r006/w0b7a/master, data/events.json) lists 49 events, but 42 of them have an empty required list, and the rest name fields without types, so a payload with a wrong type or missing field passes for most events. Give every event, including meeting, message, setting, and setup events, a typed payload (field name and type), and add a test per family that a payload of the wrong type or with a missing field is refused.
- The settings catalog in aurora_contracts (bench/r006/w0b7a/master, data/settings.json) has 92 settings with key, scope, owner, and adminOnly, but none carries a default value, and the lock record lives only in memory rather than in the schema. Add a default for every setting and a lock field to the schema, check each default against the mockup, and add a test that a reset returns the default and that a locked setting refuses a member and accepts an admin change to a new value.
- The L3 plans in bench/r006/w8fc9/specs cite the reuse cache only as a broken path (ev/reuse/<id>.json) and never name a candidate. For the features the gap matrix marks missing (for example calendar, inbox, artifacts, orgchart), read bench/reuse/<id>.json and write into each plan the best candidate project found, its licence, and the plain reason it was adopted or rejected, then make l3check.py fail a missing-row plan that lacks this.
- Every adapter in aurora_contracts is tested against a fake transport only. Stand up a small mock of AgentVerse cloudd (HTTP, standard library) that serves real route paths from the pinned source, drive the AgentVerse adapter against it over a socket, and save output showing a call with no signed-in caller, a call with a forged token, and a Viewer calling a write route are each refused before the mock sees a request, while an Owner read succeeds.

Problems:
- 2 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)
