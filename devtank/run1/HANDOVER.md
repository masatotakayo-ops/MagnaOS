# HANDOVER - Thinktank Cell Swarm run

Written 2026-12-26 01:58 by `handover`. This file replaces the conversation: a session that has read it needs nothing else from the chat.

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
Mode full | 6 cells | gate G2 CONTRACTS (2 of 7) | round 8 (round 3 in this gate) | phase referee
Entries: active 5, canon 23, pending 6, rejected 6, retired 8, queued 0
Last rounds (round: accepted / score): 2: 6 / 83  3: 6 / 100  4: 6 / 83  5: 6 / 83  6: 3 / 42  7: 5 / 100
Purpose test (G2, round 5): pillar 1 met; pillar 2 met; pillar 3 met
NEXT: dispatch every referee packet to a fresh subagent, then `settle`
```

Gate records on disk: G1-canon.md

Open questions now set for the cells:
- The merged AgentVerse file adapter still accepts a path with a leading space or a leading tilde (' /etc/cron.d/x', '~/.claude/settings.json'), and write_file sends a JSON object with a content key instead of the file bytes cloudd stores. Bring the fix into the merged package: validate each argument after the component's own rewriting, send the wire bytes cloudd expects, and add tests that fail on the current merged adapter.
- The sign-in front verifies HMAC tokens, but the plan relies on Keycloak, which signs with RS256 and publishes keys by JWKS. Replace or extend the identity contract so the Principal is built only from an RS256 token checked against a pinned key set, with tests for a wrong key, a wrong algorithm (including none and HS256 with the public key), an expired token, and a missing role, each refused before any adapter call.
- Four mockup emit calls cannot fit the event contract (job.created twice with no id, decision.needed from a toast with no id, decision.done by reaction with no id or outcome), and reaction.add has no fields at all. Decide for each whether the contract or the mockup is wrong, give reaction.add a typed payload, and add a test that runs every mockup emit site through the payload check with zero exceptions left.
- The settings service returns AURORA's last write instead of reading the owning part, does not type check values against the default, and the safety gate ignores the aur.gate setting. Give each setting a value type, refuse a wrong-typed value in a test, make get() read through the owning part's writer interface with a fake that can disagree, and decide and test what the gate does when aur.gate is off.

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

## 4. Output files still missing in the current round

- referee: packet run1/rounds/r008/referee/packet-1.md -> verdicts-1.json

## 5. In flight when this was written (agent ids, background jobs, timers)

- nothing recorded

## 6. Self-check message to schedule again

Swarm watchdog: read /home/user/MagnaOS/devtank/run1/HANDOVER.md, run `status`, resume stopped agents, continue the loop, run `handover`, schedule this check again in 15 minutes.

## 7. Next actions, in order

1. settle round 8 when verdicts-1.json exists, lead the referee's LEAD master, append scorer note, scorer, score
2. if review due and master has the path fix: gate --open, examiner

## 8. Outputs produced so far

Nothing below is in the conversation; it is all on disk or at the place named. Do not rebuild any of it: open it.

Found in the run folder:
- Leading master document: E0038 "MASTER: G2 contracts, specs, constitution, 67 of 67 breaks" (round 7), file `bench/r007/w3ebb/model.py`
- Gate file: `gates/G1-active.md` (16 KB)
- Gate file: `gates/G1-canon.md` (17 KB)
- Gate file: `gates/G1-examiner-try1.md` (5 KB)
- Gate file: `gates/G1-examiner.md` (4 KB)
- Gate file: `gates/G1-review-1.md` (5 KB)
- Gate file: `gates/G1-review-2.md` (4 KB)
- Run file: `charter.md` (8 KB)
- Run file: `decisions.md` (1 KB)
- Run file: `learnings.md` (4 KB)
- Run file: `log.md` (4 KB)
- Run file: `needs_human.md` (1 KB)
- Run file: `purpose.md` (1 KB)
- Run file: `standing_orders.md` (1 KB)
- Run file: `trunk.md` (7 KB)
- Bench work of every round (scripts, inputs, raw results): `bench/rNNN/` for 10 rounds; an accepted entry's files are at the path in its entry file under `board/entries/`

Delivered or stored outside the run folder (`outputs.md`, kept by the orchestrator: one line per file sent to the user, document, link, note or archive, with date and where it is):
- none recorded. Add a line to `outputs.md` every time something is sent, published or saved outside the run folder.

## 9. Decisions taken for the user (last 15 of `decisions.md`)

# Decisions of this run
Every choice made for the user: by the user, by the orchestrator when it fixed the frame, or automatically after the 10-minute timer. All are reversible by the user.
Format: - [date] [round] question | options | choice | reason | who decided
- [2026-12-25 23:36] [round 1] cell model | strongest for all, mid-size for all | mid-size (sonnet) for cells, strongest for referees and examiner | cost and speed standing order; the method needs one model for all cells; quality guarded by referees and sealed exam | user
- [2026-12-26 00:48] [round 5] NOCA GPL service archives | legal review; fetch at install; replace NOCA | legal review plus automatic fetch at install, NOCA kept behind the adapter | owner decision | user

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
- [2026-12-26 00:55] [round 5] [gates] G1 review 2: PASSED, sealed 6 of 7, 2 rounds in this gate, last validation scores 50 83 100 83 83 | biggest reason: TODO write it now, from the examiner report
- [2026-12-26 00:56] [round 6] [cost] G1 calibration totals: 5 rounds, about 6.4M tokens (cells 4.9M on the mid-size model, referees and scorers 1.2M, two examiners 0.3M), about 1.2M per round, 10 to 20 minutes per round, about 2.5 hours for the gate | baseline | none | biggest wastes: two rival masters per round, the master lagging its fixes, and the scorer scoring the old master; each cost about one round
- [2026-12-26 00:57] [round 6] [cost] two G2 round 1 cells both spent their turn rewriting the constitution (13 of 25 and gaps found) | about two cell turns | none yet | the orchestrator writes a complete, checkable constitution before G2 and marks it owner-locked, so cells propose changes as a note, not a candidate
- [2026-12-26 01:12] [round 7] [cells] G2 round 2: two cells both added defaults and locks for all 92 settings (101 and 103 tests) | one cell turn duplicated | none | when an open question is one job, the script should give it to one cell and the merge, not let two cells pick it

## 11. Last events (`log.md`)

- 2026-12-26 00:55  sealed checks for G2: 4 lab, 6 validation, 7 sealed
- 2026-12-26 00:55  charter amended: G2 opened: constitution, code home, carried risks
- 2026-12-26 00:55  framed gate G2 CONTRACTS
- 2026-12-26 00:55  round 6 planned: {'EXP': 2, 'MICRO': 2, 'THEO': 2, 'PRED': 0}
- 2026-12-26 01:02  round 6 collected: 6 candidates pending, 0 cells silent
- 2026-12-26 01:07  round 6 verdicts applied: +3 accepted, 3 rejected, 0 retired
- 2026-12-26 01:09  round 6 settled: +3 accepted, 3 rejected, 0 retired, score 41.7
- 2026-12-26 01:09  round 7 planned: {'EXP': 2, 'MICRO': 2, 'THEO': 2, 'PRED': 0}
- 2026-12-26 01:17  round 7 collected: 6 candidates pending, 0 cells silent
- 2026-12-26 01:26  round 7 verdicts applied: +5 accepted, 1 rejected, 3 retired
- 2026-12-26 01:26  leading master set to E0038 by the orchestrator
- 2026-12-26 01:29  round 7 settled: +5 accepted, 1 rejected, 3 retired, score 100.0 - GATE DUE
- 2026-12-26 01:29  gate review deferred by the orchestrator: Merge E0042's path-escape fix into the master: the AgentVerse file adapter must refuse any write that resolves outside the project, including through a dangling symlink, with a test against a real socket; also reconcile the three mockup event call sites that disagree with the typed payloads. Submit it as MASTER.
- 2026-12-26 01:29  round 8 planned: {'EXP': 2, 'MICRO': 2, 'THEO': 2, 'PRED': 0}
- 2026-12-26 01:49  round 8 collected: 6 candidates pending, 0 cells silent

## 12. Other files to read only when needed

- `charter.md`: the idea, bench, kill criteria and what each gate means here.
- `gates/Gn-canon.md`: what each closed gate established and the open risks it carried forward.
- `gates/Gn-examiner*.md`, `gates/Gn-review-*.md`: exam reports.
- `rounds/rNNN/summary.md`: one page per round.
- `needs_human.md`: items that need a person; never counted as proven.
