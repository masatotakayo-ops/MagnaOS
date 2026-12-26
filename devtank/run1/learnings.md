# Learnings of this run

One line at the moment something goes wrong, costs time or needs a workaround. They become the skill update at the end of the run.

Format: - [date] [round] [category] what happened | cost | what fixed it | rule to add

- [2026-12-25 23:36] [round 1] [cost] orchestrator pre-cloned 10 adopted repos (610 MB) once, read-only, before round 1 | 2 minutes | cells read the cache | always pre-clone shared sources
- [2026-12-25 23:43] [round 1] [cost] round 1 cells: 6 cells, 855k tokens total (98k to 198k each, mean 143k), wall time 7 min (slowest cell, the full matrix); mid-size model | baseline | none | report per-round cost; matrix cell is the long pole
- [2026-12-25 23:50] [round 2] [infrastructure] a cell ran cargo --version inside the read-only Buzz clone and rustup auto-installed the toolchain pinned by its rust-toolchain file | small disk and time | none yet | tell cells to run toolchain commands from outside the clones, or set RUSTUP_TOOLCHAIN in the packet
- [2026-12-25 23:58] [round 2] [cost] reuse-first top-match clones took 691 MB for 17 features | disk | kept out of git with .gitignore | clone only for missing rows, and keep clones out of the repository
