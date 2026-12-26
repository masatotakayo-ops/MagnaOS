# aurora

AURORA OS code built by the devtank swarm. Each accepted master is copied here and committed.

- `aurora_contracts/`: the G2 contracts (job model, events, settings, permissions, adapters) with tests.
- Run the tests: `sh test.sh` (three drift tests also need `AURORA_CLONES` set to the adopted repositories).

- `aurora_slice/`: the G3 slice. One command: `python3 -m aurora_slice`. Everything: `sh run.sh`.

Current master: devtank run 1, round 15 (c001: E0079 plus E0081, E0082, E0084, and the recovery repair of E0083). NOCA, the model, Buzz, mail, Keycloak, tool hands, the network policy, and the worker jail are mocks or stand-ins.
