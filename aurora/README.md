# aurora

AURORA OS code built by the devtank swarm. Each accepted master is copied here and committed.

- `aurora_contracts/`: the G2 contracts (job model, events, settings, permissions, adapters) with tests.
- `slice/`: the G3 thin slice, end to end on stand-ins (Ask, job, worker through the adapter, Decide, checker, signed Work Ledger, and the interface). Passed its sealed exam 10 of 12. Run `cd slice && sh run.sh quick`.
- `slice/`: the G3 thin slice, end to end on stand-ins: Ask, job, worker through the adapter, Decide, checker, signed Work Ledger, and the mockup's interface. Passed its sealed exam 10 of 12. Run `cd slice && sh run.sh quick`.
- Run the tests: `sh test.sh` (three drift tests also need `AURORA_CLONES` set to the adopted repositories).

Current master: devtank run 1, entry E0056 (round 10). G2 Contracts passed its sealed exam 7 of 7.

G3 Slice: devtank run 1, entry E0086 (round 15). Open risks carried to G4: one job at a time per desktop (no concurrent jobs across desktops), and one budget case.
