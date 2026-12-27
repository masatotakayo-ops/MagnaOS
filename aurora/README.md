# aurora

AURORA OS code built by the devtank swarm. Each accepted master is copied here and committed.

- `aurora_contracts/`: the G2 contracts (job model, events, settings, permissions, adapters) with tests.
- `build/`: the G5 build, the served AURORA interface on the staging stack. Every screen reads live services or says plainly that it is not connected: sign-in, setup wizard, Settings, Ask, Work, Decide, Ledger, People, Groups, Agents on Buzz, Meetings on LiveKit, Inbox, Calendar, Files, and the Admin center, with air-gapped mode enforced and Arabic right to left on every window from 320 to 1280 px. Passed its sealed exam 7 of 8. The self-approval rule ships off by default (open owner decision). Run `cd build && sh deploy/up.sh NAME && sh deploy/smoke.sh NAME`.
- `staging/`: the G4 design and staging stack (40 service designs with failure modes and detection, compose with Keycloak, LiveKit, Buzz built from source, Postgres, and Redis, smoke, restart, outage, and meeting-join checks). Passed its sealed exam 8 of 8. The self-approval rule for access changes ships off by default (open owner decision). Run `cd staging && sh deploy/up.sh NAME && sh deploy/smoke.sh NAME`.
- `slice/`: the G3 thin slice, end to end on stand-ins (Ask, job, worker through the adapter, Decide, checker, signed Work Ledger, and the interface). Passed its sealed exam 10 of 12. Run `cd slice && sh run.sh quick`.
- Run the tests: `sh test.sh` (three drift tests also need `AURORA_CLONES` set to the adopted repositories).

Current master: devtank run 1, entry E0056 (round 10). G2 Contracts passed its sealed exam 7 of 7.

G3 Slice: devtank run 1, entry E0086 (round 15). Open risks carried to G4: one job at a time per desktop (no concurrent jobs across desktops), and one budget case.

G4 Design: devtank run 1, entry E0117 (round 22), sealed exam 8 of 8. G3's carried risks (concurrent desktops, budget) are closed.

G5 Build: devtank run 1, entry E0154 (round 29), sealed exam 7 of 8. Carried to G6: the desktop switcher changes only the label; the home screen keeps showing the first desktop's numbers (see devtank/run1/gates/G5-examiner.md, S1).
