# aurora

AURORA OS code built by the devtank swarm. Each accepted master is copied here and committed.

- `aurora_contracts/`: the G2 contracts (job model, events, settings, permissions, adapters) with tests.
- Run the tests: `sh test.sh` (three drift tests also need `AURORA_CLONES` set to the adopted repositories).

- `aurora_slice/`: the G3 slice. One command: `python3 -m aurora_slice`. Everything: `sh run.sh`.

Current master: devtank run 1, round 14 (c001, E0074 plus E0073, E0075 sweep, E0077, E0078). NOCA, the model, Buzz, mail, Keycloak, tool hands, and the network policy, and the worker jail are mocks or stand-ins.
