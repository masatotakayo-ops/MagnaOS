# Learnings of this run

One line at the moment something goes wrong, costs time or needs a workaround. They become the skill update at the end of the run.

Format: - [date] [round] [category] what happened | cost | what fixed it | rule to add

- [2026-12-25 23:36] [round 1] [cost] orchestrator pre-cloned 10 adopted repos (610 MB) once, read-only, before round 1 | 2 minutes | cells read the cache | always pre-clone shared sources
- [2026-12-25 23:43] [round 1] [cost] round 1 cells: 6 cells, 855k tokens total (98k to 198k each, mean 143k), wall time 7 min (slowest cell, the full matrix); mid-size model | baseline | none | report per-round cost; matrix cell is the long pole
- [2026-12-25 23:50] [round 2] [infrastructure] a cell ran cargo --version inside the read-only Buzz clone and rustup auto-installed the toolchain pinned by its rust-toolchain file | small disk and time | none yet | tell cells to run toolchain commands from outside the clones, or set RUSTUP_TOOLCHAIN in the packet
- [2026-12-25 23:58] [round 2] [cost] reuse-first top-match clones took 691 MB for 17 features | disk | kept out of git with .gitignore | clone only for missing rows, and keep clones out of the repository
- [2026-12-26 00:02] [round 2] [gates] review due at 83 after round 2, but master carried 3 of its evidence files and 4 of 13 covered rows rerunnable | one round | deferred with the repair as the reason | at a merge gate, check that the master carries its evidence before opening the review
- [2026-12-26 00:07] [round 3] [cells] round 3 found a security flaw in AgentVerse's file API: a dangling symlink lets a write escape the project folder (reproduced) | none to the run | recorded as an open risk for G2 contracts and G6 harden | inspector reruns of covered rows find real defects; keep them
- [2026-12-26 00:26] [round 3] [orchestration] ran lead after settle, so the scorer packet still named the other master (E0018) | scored the wrong master | none needed, both reproduce | run lead before settle writes the scorer packet, right after reading referee verdicts
- [2026-12-26 00:29] [round 3] [gates] G1 review 1: FAILED, sealed 4 of 7, 3 rounds in this gate, last validation scores 50 83 100 | biggest reason: master cited summaries instead of clone lines for licences, missed the Skyfall MCP tool list, and named no Keycloak part for settings and Admin center write it now, from the examiner report
- [2026-12-26 00:40] [round 4] [script] lead can only be set after settle, but settle has already written the scorer packet, so the scorer twice scored the old master | two scores on the wrong master | none in-run | script change: settle should apply the referee's LEAD mark itself before writing the scorer packet
- [2026-12-26 00:42] [round 5] [script] gapfind accepted a covered row if any one cited path existed; a cell showed 252 of 309 citations in the master dangled | could have passed a weak master | added --strict (every cited path must resolve) | use --strict at gates
