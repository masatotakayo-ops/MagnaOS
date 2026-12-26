# HANDOVER - Thinktank Cell Swarm run

Written 2026-12-26 00:03 by `handover`. This file replaces the conversation: a session that has read it needs nothing else from the chat.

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
Mode full | 6 cells | gate G1 INVENTORY (1 of 7) | round 3 (round 3 in this gate) | phase dispatch
Entries: active 9, canon 0, pending 0, rejected 2, retired 1, queued 0
Last rounds (round: accepted / score): 1: 4 / 50  2: 6 / 83
Submissions in: 0 of 6
Purpose test (G1, round 0): pillar 1 met; pillar 2 open; pillar 3 open
NEXT: dispatch every packet in the current round to a fresh subagent, then `collect`
```

Gate records on disk: none yet

Open questions now set for the cells:
- In the master gap matrix, six rows that are not covered (people, groups, channels, devices, network, widgets) list only an adopted component and no AURORA service. For each, name the AURORA service that closes the stated gap and the exact adopted interface (route, event kind, rpc, or env line, with path:line in the bench clones) it calls, and confirm the line by sed output saved to a file.
- Of 13 rows marked covered, only gate, workers, deskagent, and store have a command a checker can rerun; projects, files, terminal, vscode, mcp, wall, flows, updates, and backups rest on cited lines alone. Write one short script per row (or one script for all) that, from the bench clones, prints a number proving the route or behaviour exists (for example route handler bodies, not only declarations), save its output, and downgrade any row the script cannot support.
- The matrix maps AURORA Groups to Buzz create group (kind 9007), yet Buzz's channel type 'group' refuses agents (groups.rs:51,331), Buzz caps a DM at 9 people including the caller while the mockup allows 9 others, agents default to add policy 'anyone', and no owner foreign key exists. Decide from source how groups, DMs, and agent members must map onto Buzz (channels, kinds, policies), cite path:line for each, and state the resulting status of the people, agents, and groups rows.
- Settle the open licence facts with evidence from the clones or fetched upstream files: is livekit-local-inference (LiveKit Model License) a hard install dependency of livekit-agents or optional, and can AURORA ship meetings without it; what licence does Buzz's pgsty/silo image carry and which Redis version does Buzz pin. Cite manifest lines or saved fetches, and say for each whether AURORA can sell its bundle as is.

## 3. Standing orders from the user (`standing_orders.md`)

# Standing orders (owner's words, 25 December 2026)
- "throughout the work let's find practical ways to decrease costs while making sure quality is not affected. Speed is paramount as well."
- Scope: G1 to G3 now; G4 to G7 once the real server is in place.
- Accepted masters committed and pushed to the development branch only (claude/dazzling-galileo-okcsfa), never to main, no pull requests unless asked.
- Only reversible technical choices may be auto-decided after 10 minutes; product decisions go to the register and pause only that track.
- Calibration first: 6 cells, G1, about 4 rounds; report measured cost per round before scaling.
- One short narrated explainer film at the end of each run.
- No build on open decisions (CLAUDE.md rule 1); keep the live progress view current (rule 2).

## 4. Output files still missing in the current round

- cell c001: packet run1/rounds/r003/packets/c001.md -> out/c001.json
- cell c002: packet run1/rounds/r003/packets/c002.md -> out/c002.json
- cell c003: packet run1/rounds/r003/packets/c003.md -> out/c003.json
- cell c004: packet run1/rounds/r003/packets/c004.md -> out/c004.json
- cell c005: packet run1/rounds/r003/packets/c005.md -> out/c005.json
- cell c006: packet run1/rounds/r003/packets/c006.md -> out/c006.json

## 5. In flight when this was written (agent ids, background jobs, timers)

- nothing recorded

## 6. Self-check message to schedule again

Swarm watchdog: read /home/user/MagnaOS/devtank/run1/HANDOVER.md, run `status`, resume stopped agents, continue the loop, run `handover`, schedule this check again in 15 minutes.

## 7. Next actions, in order

1. collect round 3 when six out files exist, referee, settle, scorer, score
2. if review due and master carries its evidence: gate --open, examiner on strongest model
3. then report G1 to owner with measured cost per round, commit and push

## 8. Outputs produced so far

Nothing below is in the conversation; it is all on disk or at the place named. Do not rebuild any of it: open it.

Found in the run folder:
- Leading master document: E0009 "MASTER: G1 gap matrix, 13 covered, 27 partial, 15 missing" (round 2), file `bench/r002/wf2fd/MASTER.md`
- Run file: `charter.md` (7 KB)
- Run file: `decisions.md` (1 KB)
- Run file: `learnings.md` (1 KB)
- Run file: `log.md` (1 KB)
- Run file: `needs_human.md` (1 KB)
- Run file: `purpose.md` (1 KB)
- Run file: `standing_orders.md` (1 KB)
- Run file: `trunk.md` (8 KB)
- Bench work of every round (scripts, inputs, raw results): `bench/rNNN/` for 5 rounds; an accepted entry's files are at the path in its entry file under `board/entries/`

Delivered or stored outside the run folder (`outputs.md`, kept by the orchestrator: one line per file sent to the user, document, link, note or archive, with date and where it is):
- none recorded. Add a line to `outputs.md` every time something is sent, published or saved outside the run folder.

## 9. Decisions taken for the user (last 15 of `decisions.md`)

# Decisions of this run
Every choice made for the user: by the user, by the orchestrator when it fixed the frame, or automatically after the 10-minute timer. All are reversible by the user.
Format: - [date] [round] question | options | choice | reason | who decided
- [2026-12-25 23:36] [round 1] cell model | strongest for all, mid-size for all | mid-size (sonnet) for cells, strongest for referees and examiner | cost and speed standing order; the method needs one model for all cells; quality guarded by referees and sealed exam | user

## 10. Lessons of this run so far (last 25 of `learnings.md`)

# Learnings of this run
One line at the moment something goes wrong, costs time or needs a workaround. They become the skill update at the end of the run.
Format: - [date] [round] [category] what happened | cost | what fixed it | rule to add
- [2026-12-25 23:36] [round 1] [cost] orchestrator pre-cloned 10 adopted repos (610 MB) once, read-only, before round 1 | 2 minutes | cells read the cache | always pre-clone shared sources
- [2026-12-25 23:43] [round 1] [cost] round 1 cells: 6 cells, 855k tokens total (98k to 198k each, mean 143k), wall time 7 min (slowest cell, the full matrix); mid-size model | baseline | none | report per-round cost; matrix cell is the long pole
- [2026-12-25 23:50] [round 2] [infrastructure] a cell ran cargo --version inside the read-only Buzz clone and rustup auto-installed the toolchain pinned by its rust-toolchain file | small disk and time | none yet | tell cells to run toolchain commands from outside the clones, or set RUSTUP_TOOLCHAIN in the packet
- [2026-12-25 23:58] [round 2] [cost] reuse-first top-match clones took 691 MB for 17 features | disk | kept out of git with .gitignore | clone only for missing rows, and keep clones out of the repository
- [2026-12-26 00:02] [round 2] [gates] review due at 83 after round 2, but master carried 3 of its evidence files and 4 of 13 covered rows rerunnable | one round | deferred with the repair as the reason | at a merge gate, check that the master carries its evidence before opening the review

## 11. Last events (`log.md`)

# Run log
- 2026-12-25 23:34  run created: 6 cells, mode full, seed 101
- 2026-12-25 23:35  sealed checks for G1: 4 lab, 6 validation, 7 sealed
- 2026-12-25 23:35  purpose test at G1: 1 met, 2 open, 3 open
- 2026-12-25 23:35  framed gate G1 INVENTORY
- 2026-12-25 23:35  round 1 planned: {'EXP': 2, 'MICRO': 3, 'THEO': 1, 'PRED': 0}
- 2026-12-25 23:43  round 1 collected: 6 candidates pending, 0 cells silent
- 2026-12-25 23:46  round 1 verdicts applied: +4 accepted, 2 rejected, 0 retired
- 2026-12-25 23:48  round 1 settled: +4 accepted, 2 rejected, 0 retired, score 50.0
- 2026-12-25 23:48  round 2 planned: {'EXP': 2, 'MICRO': 3, 'THEO': 1, 'PRED': 0}
- 2026-12-25 23:55  round 2 collected: 6 candidates pending, 0 cells silent
- 2026-12-26 00:00  round 2 verdicts applied: +6 accepted, 0 rejected, 1 retired
- 2026-12-26 00:02  round 2 settled: +6 accepted, 0 rejected, 1 retired, score 83.3 - GATE DUE
- 2026-12-26 00:02  gate review deferred by the orchestrator: The master must carry every evidence file it cites inside its own folder, and every covered row must have a command a checker can rerun from the bench clones that prints proof; downgrade any row that cannot be proven. Also cite the reuse-first cache in run1/bench/reuse for every missing row and say which candidate, if any, could deliver it.
- 2026-12-26 00:02  round 3 planned: {'EXP': 2, 'MICRO': 2, 'THEO': 1, 'PRED': 1}

## 12. Other files to read only when needed

- `charter.md`: the idea, bench, kill criteria and what each gate means here.
- `gates/Gn-canon.md`: what each closed gate established and the open risks it carried forward.
- `gates/Gn-examiner*.md`, `gates/Gn-review-*.md`: exam reports.
- `rounds/rNNN/summary.md`: one page per round.
- `needs_human.md`: items that need a person; never counted as proven.
