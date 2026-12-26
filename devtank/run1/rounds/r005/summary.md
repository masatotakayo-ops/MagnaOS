# Round 5 - gate G1 INVENTORY

Roles: EXP 2, MICRO 3, THEO 1, PRED 0
Accepted 6, rejected 0, refuted 2, pruned 0. Active entries: 23.
Validation score: 83 / 100

Accepted:
- E0025 [probe] 4662 packages scanned: crate labels hide GPL espeak-ng in buzz-voice  (gain 2)
- E0026 [probe] Plain gapfind passes E0022 while 252 of 309 citations dangle  (gain 2)
- E0027 [data] Published AgentVerse v0.2.0 runs here but lacks 169 source routes  (gain 2)
- E0028 [data] MASTER now scores 10-30-15 under the plain gapfind command  (gain 2)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (gain 3)
- E0030 [data] MASTER: 10-30-15 with tool lists, settings split, NOCA archives  (gain 2)

Refuted or replaced: E0013, E0022

Open questions:
- The current master's licence section says Rust and npm dependency licences were not scanned and gives BLOCKED counts on 23 rows, while a separate scan of 4662 lock-file packages found buzz-voice statically linking GPL-3.0 espeak-ng through sherpa-onnx-sys and gave BLOCKED=2 of 68 rows. Which is right? Carry the package scan, the buzz-voice finding with path:line, and one reconciled bill of materials count into the master's licence tables.
- The vscode row is partial but names no AURORA service and only a Coder module declaration as its interface. Which AURORA service, or which adopted part, delivers VS Code in project tools, including an air-gapped install where code-server and its extensions cannot be fetched? Name the service, the outside interface it builds on with path:line, and what exactly is missing.
- Covered rows such as projects, files, terminal, mcp, flows, updates, and backups rest on source chains only, never executed, while the published AgentVerse v0.2.0 binary lacks most source routes. Can one shared, cached build of cloudd, agents, and agentd at the pinned commit be made here so at least three of these covered rows are shown by a real call to a running service? Save the commands and outputs, or state precisely what blocks the build.
- Several partial rows (personal, wall, deskagent, settings, admincenter) list an interface without a line-checked outside call that the AURORA service would use. For each of these five rows, give the exact adopted route, RPC, or tool it calls, with path:line in the bench clones, and say whether that interface sits behind the default-deny role proxy.

GATE REVIEW DUE: validation score 83 is at or above 80.
