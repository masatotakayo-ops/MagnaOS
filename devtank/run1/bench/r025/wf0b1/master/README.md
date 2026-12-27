# aurora

## G4 design master

`DESIGN.md` is the gate document. `deploy/compose.yaml`, `deploy/up.sh`, `deploy/smoke.sh`, and `deploy/restart_check.sh` run the staging stack.

## Round 15 master (merge of E0081, E0082, E0083's recovery, and E0084)

See `../merge.md` for what each check answers, the four closed slots, and the limits. New here: `aurora_slice/workers.py` (the one door to a
worker), `ticket_worker.py` (a second worker, mock), `witness.py` (outside head witness, `AURORA_WITNESS=DIR`), `crash.py` (kill sweeps),
`tools/no_standin.py`. Sections below that give older counts or budget rules are superseded by `../merge.md`.


AURORA OS code built by the devtank swarm. Each accepted master is copied here and committed.

- `aurora_contracts/`: the G2 contracts (job model, events, settings, permissions, adapters) with tests.
- Run the tests: `sh test.sh` (three drift tests also need `AURORA_CLONES` set to the adopted repositories).

- `aurora_slice/`: the G3 slice. One command: `python3 -m aurora_slice`. Everything: `sh run.sh`.

Current master: devtank run 1, round 14 (c001, E0074 plus E0073, E0075 sweep, E0077, E0078). NOCA, the model, Buzz, mail, Keycloak, tool hands, and the network policy, and the worker jail are mocks or stand-ins.
