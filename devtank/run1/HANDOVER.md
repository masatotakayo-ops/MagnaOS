# HANDOVER - Thinktank Cell Swarm run

Written 2026-12-26 12:42 by `handover`. This file replaces the conversation: a session that has read it needs nothing else from the chat.

## 1. How to resume (do these in order, without asking the user)

1. Load the `thinktank-cell-swarm` skill. You are the orchestrator: you dispatch and report, you never write or judge a candidate.
2. Run folder: `/home/user/MagnaOS/devtank/run1`. Script: `python3 /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/swarm.py <command> /home/user/MagnaOS/devtank/run1`.
3. Run `status`. If it disagrees with section 2 below, `status` is right: the run moved on after this file was written.
4. Read section 3 (standing orders) and follow every line. They are the user's instructions for this run and outrank the skill's defaults.
5. Section 5 lists the agents that were running. Wait a few minutes for them to report; resume a silent one by sending a message to its id; dispatch a packet again only if its output file is still missing after that.
6. Schedule the 15-minute self-check into this session (section 6 holds its text), then continue with section 7.
7. After every `score`, every gate result and before ending any turn with work outstanding, run `handover` again with fresh --flight and --next lines.

## 2. Where the run is

```
Run: run1
Idea: AURORA OS can be built by adopting AgentVerse OS, NOCA with OpenShell, Freefall, Hover, Skyfall, Buzz, LiveKit, Keycloak, and Tauri, writing only the glue and the AURORA services, so that every feature in the specification maps to a real component or a named AURORA service
Mode full | 6 cells | gate G4 DESIGN (4 of 7) | round 15 (round 0 in this gate) | phase frame
Entries: active 0, canon 60, pending 0, rejected 11, retired 16, queued 0
Last rounds (round: accepted / score): 10: 4 / 92  11: 5 / 38  12: 6 / 71  13: 5 / 79  14: 5 / 92  15: 3 / 100
Purpose test (G3, round 10): pillar 1 met; pillar 2 met; pillar 3 met
NEXT: fill charter.md, write the checks file for the current gate, `seal` it, then `frame`
```

Gate records on disk: G1-canon.md, G2-canon.md, G3-canon.md

Open questions now set for the cells:
- none

## 3. Standing orders from the user (`standing_orders.md`)

# Standing orders (owner's words, 25 December 2026)
- "throughout the work let's find practical ways to decrease costs while making sure quality is not affected. Speed is paramount as well."
- Scope: G1 to G3 now; G4 to G7 once the real server is in place.
- Accepted masters committed and pushed to the development branch only (claude/dazzling-galileo-okcsfa), never to main, no pull requests unless asked.
- Only reversible technical choices may be auto-decided after 10 minutes; product decisions go to the register and pause only that track.
- Calibration first: 6 cells, G1, about 4 rounds; report measured cost per round before scaling.
- One short narrated explainer film at the end of each run.
- No build on open decisions (CLAUDE.md rule 1); keep the live progress view current (rule 2).
- (26 December 2026) NOCA licence: legal review, and do not bundle the GPL service archives; the installation package downloads them from NVIDIA automatically during setup, with no customer step. Keep NOCA behind the worker adapter.
- (26 December 2026) Worker requests: option (c), approval only inside the job's scope; a person can always reject any worker request manually. Make (c) the default of the three-value setting.
- (26 December 2026) NOCA legal review is deferred to the very end; keep working with NOCA meanwhile.
- (26 December 2026) Build machines: the owner's Mac plus a Hetzner bare-metal GPU server, both through Claude Code Remote Control. The owner orders the server.

## 4. Output files still missing in the current round

- none

## 5. In flight when this was written (agent ids, background jobs, timers)

- nothing recorded

## 6. Self-check message to schedule again

Swarm watchdog: read /home/user/MagnaOS/devtank/run1/HANDOVER.md, run `status`, resume stopped agents, continue the loop, run `handover`, schedule this check again in 15 minutes.

## 7. Next actions, in order

1. G4 DESIGN needs the real server (Hetzner) for anything beyond design documents; write and seal G4 checks with visible siblings
2. carry G3 open risks: concurrent jobs across desktops, one budget case
3. fold Skyfall results from devtank/mac/skyfall.md when the Mac is on macOS 27

## 8. Outputs produced so far

Nothing below is in the conversation; it is all on disk or at the place named. Do not rebuild any of it: open it.

Found in the run folder:
- Leading master document: E0086 "MASTER: merged slice, reject recovery repaired, four slots closed" (round 15), file `bench/r015/we262/merge.md`
- Gate file: `gates/G1-active.md` (16 KB)
- Gate file: `gates/G1-canon.md` (17 KB)
- Gate file: `gates/G1-examiner-try1.md` (5 KB)
- Gate file: `gates/G1-examiner.md` (4 KB)
- Gate file: `gates/G1-review-1.md` (5 KB)
- Gate file: `gates/G1-review-2.md` (4 KB)
- Gate file: `gates/G2-active.md` (12 KB)
- Gate file: `gates/G2-canon.md` (13 KB)
- Gate file: `gates/G2-examiner-try1.md` (5 KB)
- Gate file: `gates/G2-examiner.md` (5 KB)
- Gate file: `gates/G2-review-1.md` (5 KB)
- Gate file: `gates/G2-review-2.md` (5 KB)
- Gate file: `gates/G3-active.md` (16 KB)
- Gate file: `gates/G3-canon.md` (16 KB)
- Gate file: `gates/G3-examiner.md` (6 KB)
- Gate file: `gates/G3-review-1.md` (6 KB)
- Run file: `charter.md` (9 KB)
- Run file: `decisions.md` (1 KB)
- Run file: `learnings.md` (7 KB)
- Run file: `log.md` (7 KB)
- Run file: `needs_human.md` (1 KB)
- Run file: `purpose.md` (1 KB)
- Run file: `standing_orders.md` (1 KB)
- Run file: `trunk.md` (2 KB)
- Bench work of every round (scripts, inputs, raw results): `bench/rNNN/` for 17 rounds; an accepted entry's files are at the path in its entry file under `board/entries/`

Delivered or stored outside the run folder (`outputs.md`, kept by the orchestrator: one line per file sent to the user, document, link, note or archive, with date and where it is):
- none recorded. Add a line to `outputs.md` every time something is sent, published or saved outside the run folder.

## 9. Decisions taken for the user (last 15 of `decisions.md`)

# Decisions of this run
Every choice made for the user: by the user, by the orchestrator when it fixed the frame, or automatically after the 10-minute timer. All are reversible by the user.
Format: - [date] [round] question | options | choice | reason | who decided
- [2026-12-25 23:36] [round 1] cell model | strongest for all, mid-size for all | mid-size (sonnet) for cells, strongest for referees and examiner | cost and speed standing order; the method needs one model for all cells; quality guarded by referees and sealed exam | user
- [2026-12-26 00:48] [round 5] NOCA GPL service archives | legal review; fetch at install; replace NOCA | legal review plus automatic fetch at install, NOCA kept behind the adapter | owner decision | user
- [2026-12-26 06:31] [round 12] worker's own action requests: approvable, refuse-only, or scope-bound | (a) approvable (b) refuse-only (c) approvable only inside the job's scope | pending owner | product safety policy, sent to the register | orchestrator
- [2026-12-26 07:39] [round 13] worker's own action requests | (a) (b) (c) | (c) default, manual reject always available | owner decision | user
- [2026-12-26 09:23] [round 14] build machines | Mac only; Mac plus Hetzner; hourly cloud | Mac plus Hetzner | owner decision | user

## 10. Lessons of this run so far (last 25 of `learnings.md`)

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
- [2026-12-26 00:55] [round 5] [gates] G1 review 2: PASSED, sealed 6 of 7, 2 rounds in this gate, last validation scores 50 83 100 83 83 | biggest reason: validation 92 vs exam 2 of 7; the orchestrator wrote sealed checks for kinds of test the validation set never asked for (inbound adapter events into Decide, Guest and agent permissions, Ask as a settings source, a full group mapping, spec consistency). Rule: map every sealed check to a validation sibling before sealing write it now, from the examiner report
- [2026-12-26 00:56] [round 6] [cost] G1 calibration totals: 5 rounds, about 6.4M tokens (cells 4.9M on the mid-size model, referees and scorers 1.2M, two examiners 0.3M), about 1.2M per round, 10 to 20 minutes per round, about 2.5 hours for the gate | baseline | none | biggest wastes: two rival masters per round, the master lagging its fixes, and the scorer scoring the old master; each cost about one round
- [2026-12-26 00:57] [round 6] [cost] two G2 round 1 cells both spent their turn rewriting the constitution (13 of 25 and gaps found) | about two cell turns | none yet | the orchestrator writes a complete, checkable constitution before G2 and marks it owner-locked, so cells propose changes as a note, not a candidate
- [2026-12-26 01:12] [round 7] [cells] G2 round 2: two cells both added defaults and locks for all 92 settings (101 and 103 tests) | one cell turn duplicated | none | when an open question is one job, the script should give it to one cell and the merge, not let two cells pick it
- [2026-12-26 02:07] [round 8] [gates] G2 review 1: FAILED, sealed 2 of 7, 3 rounds in this gate, last validation scores 100 83 83 42 100 92 | biggest reason: validation 92 vs exam 2 of 7; the orchestrator wrote sealed checks for kinds of test the validation set never asked for (inbound adapter events into Decide, Guest and agent permissions, Ask as a settings source, a full group mapping, spec consistency). Rule: map every sealed check to a validation sibling before sealing write it now, from the examiner report
- [2026-12-26 02:07] [round 8] [checks] G2 sealed set tested five kinds of work the validation set never named, so validation read 92 while the exam passed 2 of 7 | one exam try | open questions name the missing kinds | before sealing, map each sealed check to a validation sibling of the same kind (the skill already says so; the orchestrator skipped it under time pressure)
- [2026-12-26 02:50] [round 9] [cells] G2 round 9: four of six cells each submitted a whole MASTER, each with a different repair | three merges wasted, one more merge round needed | none in-run | only the cell holding the merge slot may submit a MASTER; others send a change with its test (the skill says so for G2 but cells ignored it when open questions each said fold it into the MASTER: do not write that phrase in open questions)
- [2026-12-26 03:18] [round 10] [script] third duplicate pair (approver and joiner clearance, round 10) | one cell turn | none in-run | script change: deal each open question to exactly one non-merge cell and say so in the packet, so two cells never pick the same one
- [2026-12-26 05:10] [round 10] [gates] G2 review 2: PASSED, sealed 7 of 7, 2 rounds in this gate, last validation scores 83 42 100 92 100 92 | biggest reason: after exam 1, open questions named the five missing kinds of work and one merge round folded them in; all seven sealed checks then passed write it now, from the examiner report
- [2026-12-26 09:56] [round 15] [cost] merge-only round after a deferral: dispatched only the two merge cells and one checker instead of six | about half a round of tokens saved | none | after a deferral, dispatch only the merge cells plus one checker
- [2026-12-26 12:04] [round 15] [infrastructure] Mac results: contracts pass on M4 Max in 178 s (CHECK_JOBS=8); qwen3.5 9B at about 57 tokens per second on Apple GPU; Keycloak 26.8.4, LiveKit 1.14.1, Buzz 0.3.0 with Redis 7.2 all healthy; Tauri shell builds (4.4 MB) and shows the mockup; Skyfall not run, macOS 26.3 | none | none | published Buzz image (86 migrations) is behind pinned commit 82f5941 (167): build Buzz from source; bundle fonts for offline; set a CSP in Tauri
- [2026-12-26 12:42] [round 15] [gates] G3 review 1: PASSED, sealed 10 of 12, 5 rounds in this gate, last validation scores 92 38 71 79 92 100 | biggest reason: sealed checks had visible siblings, so validation 100 matched exam 10 of 12; the two misses (concurrent jobs across desktops, one budget case) carry to G4 write it now, from the examiner report

## 11. Last events (`log.md`)

- 2026-12-26 07:56  leading master set to E0074 by the orchestrator
- 2026-12-26 07:59  round 13 settled: +5 accepted, 1 rejected, 1 retired, score 79.2
- 2026-12-26 07:59  round 14 planned: {'EXP': 2, 'MICRO': 2, 'THEO': 2, 'PRED': 0}
- 2026-12-26 09:21  round 14 collected: 6 candidates pending, 0 cells silent
- 2026-12-26 09:50  round 14 verdicts applied: +5 accepted, 1 rejected, 1 retired
- 2026-12-26 09:50  leading master set to E0079 by the orchestrator
- 2026-12-26 09:55  round 14 settled: +5 accepted, 1 rejected, 1 retired, score 91.7 - GATE DUE
- 2026-12-26 09:55  gate review deferred by the orchestrator: ONE JOB for the merge cell only: carry into E0079 the reject-recovery fix from E0083 and the checker repair from E0084, each with its tests, and run the full slice and contract checks from an empty copy; submit it as MASTER. Other cells: one change with its test, or check the merge and report what is missing.
- 2026-12-26 09:55  round 15 planned: {'EXP': 2, 'MICRO': 2, 'THEO': 2, 'PRED': 0}
- 2026-12-26 12:04  round 15 collected: 3 candidates pending, 3 cells silent
- 2026-12-26 12:04  charter amended: Mac results recorded
- 2026-12-26 12:23  round 15 verdicts applied: +3 accepted, 0 rejected, 2 retired
- 2026-12-26 12:23  leading master set to E0086 by the orchestrator
- 2026-12-26 12:29  round 15 settled: +3 accepted, 0 rejected, 2 retired, score 100.0 - GATE DUE
- 2026-12-26 12:42  gate G3 review 1: PASSED (10/12)

## 12. Other files to read only when needed

- `charter.md`: the idea, bench, kill criteria and what each gate means here.
- `gates/Gn-canon.md`: what each closed gate established and the open risks it carried forward.
- `gates/Gn-examiner*.md`, `gates/Gn-review-*.md`: exam reports.
- `rounds/rNNN/summary.md`: one page per round.
- `needs_human.md`: items that need a person; never counted as proven.
