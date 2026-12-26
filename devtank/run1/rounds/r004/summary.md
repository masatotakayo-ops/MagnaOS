# Round 4 - gate G1 INVENTORY

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 6, rejected 0, refuted 1, pruned 0. Active entries: 19.
Validation score: 83 / 100

Accepted:
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (gain 2)
- E0020 [data] MASTER: licences by path:line; NOCA service archives block sale  (gain 2)
- E0021 [data] Settings split: 8 of 92 held by adopted parts today  (gain 2)
- E0022 [data] MASTER: 10-30-15 matrix, every licence fact cited to file and line  (gain 3)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (gain 2)
- E0024 [law] Device Bridge law: desktop agents need an AURORA service on-device  (gain 2)

Refuted or replaced: E0018

Open questions:
- Active matrices disagree on the covered count: 10, 11, and 12. The vscode row is covered on one line, a module "code-server" declaration at AgentVerse-OS/templates/incus/main.tf:207, and deskagent and wall move between covered and partial. Settle each contested row with source showing the capability acts (the editor opens inside a project; the agent reaches a remote server), or downgrade it naming the exact missing piece and the AURORA service. Also explain why plant.py prints 5 caught and 2 missed while the claim is 6 of 6, and report one count.
- The gap finder run exactly as the charter writes it (gapfind.py matrix bench/spec/features.json MASTER.md, no --roots) scores the current master 0 covered, 40 partial, 15 missing, because clone paths like AgentVerse-OS/... do not resolve from the matrix's folder; only with --roots naming the run folder and the bench clones does it give 11, 29, 15. Make the matrix's evidence resolve under the plain command (for example a symlink to the clones beside the matrix, or absolute paths) and show the plain command's output equals the stated count.
- The licence table of the current master omits copyleft parts NOCA ships in its service archives: MouseInfo 0.1.3 GPL-3.0-or-later (NOCA/controllers/scripts/stage_package.py:33) and GNU Readline (NOCA/agent/compliance/COPYLEFT_USAGE.md:17), and its 19-row bill of materials shows BLOCKED=0 while its own text says stock Buzz Redis cannot be sold. Rust crate and npm trees of AgentVerse, Buzz, and Tauri were never scanned. Using their Cargo.lock and package-lock files, list every transitive package with its licence, add copyleft ones to one bill of materials, and report the blocked count.
- No AgentVerse cloudd or agents interface has ever been called: every covered AgentVerse row is a route-to-line chain, and the build stopped at cargo metadata --offline with exit 101. Find the cheapest way to run one real cloudd or agents binary here (a release binary or container image published by the project, or a minimal offline build of one crate), then call at least three cited routes such as GET /api/setup, GET /agents/api/routines, and GET /api/backups. Save outputs and state which rows move from source only to run here.
