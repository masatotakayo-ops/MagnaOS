# Round 3 - gate G1 INVENTORY

Roles: EXP 2, MICRO 2, THEO 1, PRED 1
Accepted 6, rejected 0, refuted 1, pruned 0. Active entries: 14.
Validation score: 100 / 100

Accepted:
- E0013 [forecast] MASTER: 11-29-15 matrix, rerunnable proofs, and acceptance tests  (gain 2)
- E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail  (gain 2)
- E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable  (gain 2)
- E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended  (gain 2)
- E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents  (gain 2)
- E0018 [data] MASTER: merged G1 matrix, 13 covered rows each with rerunnable proof  (gain 2)

Refuted or replaced: E0009

Open questions:
- The master marks vscode and wall covered, but vscode's proof is one line (a code-server module declaration in AgentVerse-OS/templates/incus/main.tf:207) and NOCA's VM dashboard at internal/vmdashboard/server.go:55 lists VMs with no agent or task field, as E0014 argues. Settle each row: find source that shows the editor actually opens in a project and the grid shows which agent runs which task, or downgrade it to partial with the exact missing piece and the AURORA service that fills it. Reconcile the 11 against 13 covered count.
- Buzz people and groups rules disagree across entries. One reading caps the mockup DM picker at 8 others; another says buzz/crates/buzz-relay/src/handlers/command_executor.rs:612-614 filters agents out and counts people only, possibly including the caller. One says AURORA Groups map to channels; another to kind 9007 stream or forum. Compile the cap check and the group-type decision verbatim with test inputs (8, 9, 10 people, with and without agents, with caller) and state one rule each, with numbers, plus how a person adds an owner_only agent to a group DM.
- The bill of materials the licence gate reads (ev/bom.json in the current master folder) has 19 rows and no row for Buzz's compose services: redis:7-alpine (resolves to a source-available 7.4), pgsty/silo (AGPL-3.0), or the Helm chart's Redis. Add those rows with licence and mode, run the gate script on the old and the overridden compose (redis 7.2 or Valkey), and report blocked counts for each, plus the livekit-local-inference removal path as a recorded exception, so one file decides whether the bundle can be sold.
- Most covered rows are source chains, not runs, and no non-covered row's interface was ever called: cloudd, agents, and the Buzz relay were never built because Rust crates were not fetched. Find the cheapest route to execute at least one real request per base service here, such as a vendored or offline cargo build of one crate, a published container image, or a release binary, and call three cited interfaces (for example GET /api/setup, GET /agents/api/routines, Buzz POST /events). Save outputs and state which rows move from source only to run here.

GATE REVIEW DUE: validation score 100 is at or above 80.
