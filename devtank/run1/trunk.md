# Trunk - gate G2 CONTRACTS, after round 6

The swarm's shared canon: the 20 most valuable accepted entries, rebuilt every round, plus 4 open slots. Everything else accepted is on the whiteboard.

## Kept
- E0033 [data] Contracts master: aurora_contracts, 95 tests, 53 of 53 breaks caught - bench/r006/w0b7a/master holds the job model, event contract, settings schema (92 settings), permission model, safety gate, and 10 adapter interfaces (49 pinned source or documentation references); `sh test.sh` on an empty copy gives 92 passed, 3 skipped, 95 passed with the clones, and 53 of 53 planted contract breaks fail the suite. The mockup emits 22 events missing from the architecture's event table, and AgentVerse's permission body accepts remember, scope, and permissions, which the adapter must refuse or a standing grant skips the gate. Limits: adapters were run against fake transports only (NOCA's own parser accepted all 6 commands); LiveKit and OpenShell message fields and Keycloak bodies are not checked.
- E0032 [probe] L3 specs for all 55 features, with a check catching 13 plants - gen.py writes spec.md, plan.md, and tasks.md (165 files, Spec Kit headings) for all 55 features from the E0030 matrix, each plan naming its contracts (4 core contracts and 10 adapters, 14 names). l3check.py passes 55 of 55 with 0 errors, catches 13 of 13 planted defects from a clean baseline, and passes 0 of 55 on a folder with no specs. Limits: stories and acceptance scenarios are templated, content is only as deep as each matrix row, and contract names stay unresolved until the merger runs l3check.py with --package on the contracts master (module names: aurora_contracts.job, events, settings, permissions, adapters.<component>).
- E0034 [data] One command runs 16 contracts from empty checkout; plain pytest insufficient - In a fresh clone with an empty HOME, `python3 check.py` on the seed aurora_contracts master (job, event, settings, permission, and 12 adapter contracts) prints per-contract counts: 21 of 21 tests passed and 19 of 19 planted breaks caught. Plain `python3 -m pytest -q` exits 0 in 5 planted hazards that check.py fails (test file deleted, new contract with no test, contract deleted with its test, skip, gutted test), and under PYTEST_ADDOPTS it runs 1 of 21 where check.py runs all 21. Limits: adapters are tested with fakes, not the real components; pytest and Python 3.11 or later must be present; run here on 3.13 only; store apps and Private Discuss have no adapter.

## Open slots
- (none recorded - find the weakest point of the kept lines)

## Canon from earlier gates (settled; full text in gates/)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0021 [data] Settings split: 8 of 92 held by adopted parts today  (G1)
- E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (G1)
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (G1)
- E0020 [data] MASTER: licences by path:line; NOCA service archives block sale  (G1)
- E0024 [law] Device Bridge law: desktop agents need an AURORA service on-device  (G1)
- E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable  (G1)
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour  (G1)
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL  (G1)
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects  (G1)
- E0030 [data] MASTER: 10-30-15 with tool lists, settings split, NOCA archives  (G1)
- E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended  (G1)
- E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents  (G1)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0025 [probe] 4662 packages scanned: crate labels hide GPL espeak-ng in buzz-voice  (G1)
- E0026 [probe] Plain gapfind passes E0022 while 252 of 309 citations dangle  (G1)
- E0027 [data] Published AgentVerse v0.2.0 runs here but lacks 169 source routes  (G1)
- E0028 [data] MASTER now scores 10-30-15 under the plain gapfind command  (G1)
- E0012 [probe] ifcheck: every non-covered row now names a checked outside interface  (G1)
