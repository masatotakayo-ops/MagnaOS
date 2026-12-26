# Round 2 - gate G1 INVENTORY

Roles: EXP 2, MICRO 3, THEO 1, PRED 0
Accepted 6, rejected 0, refuted 1, pruned 0. Active entries: 9.
Validation score: 83 / 100

Accepted:
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour  (gain 2)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (gain 2)
- E0009 [data] MASTER: G1 gap matrix, 13 covered, 27 partial, 15 missing  (gain 3)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (gain 2)
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL  (gain 2)
- E0012 [probe] ifcheck: every non-covered row now names a checked outside interface  (gain 2)

Refuted or replaced: E0003

Open questions:
- In the master gap matrix, six rows that are not covered (people, groups, channels, devices, network, widgets) list only an adopted component and no AURORA service. For each, name the AURORA service that closes the stated gap and the exact adopted interface (route, event kind, rpc, or env line, with path:line in the bench clones) it calls, and confirm the line by sed output saved to a file.
- Of 13 rows marked covered, only gate, workers, deskagent, and store have a command a checker can rerun; projects, files, terminal, vscode, mcp, wall, flows, updates, and backups rest on cited lines alone. Write one short script per row (or one script for all) that, from the bench clones, prints a number proving the route or behaviour exists (for example route handler bodies, not only declarations), save its output, and downgrade any row the script cannot support.
- The matrix maps AURORA Groups to Buzz create group (kind 9007), yet Buzz's channel type 'group' refuses agents (groups.rs:51,331), Buzz caps a DM at 9 people including the caller while the mockup allows 9 others, agents default to add policy 'anyone', and no owner foreign key exists. Decide from source how groups, DMs, and agent members must map onto Buzz (channels, kinds, policies), cite path:line for each, and state the resulting status of the people, agents, and groups rows.
- Settle the open licence facts with evidence from the clones or fetched upstream files: is livekit-local-inference (LiveKit Model License) a hard install dependency of livekit-agents or optional, and can AURORA ship meetings without it; what licence does Buzz's pgsty/silo image carry and which Redis version does Buzz pin. Cite manifest lines or saved fetches, and say for each whether AURORA can sell its bundle as is.

Problems:
- 2 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)

GATE REVIEW DUE: validation score 83 is at or above 80.
