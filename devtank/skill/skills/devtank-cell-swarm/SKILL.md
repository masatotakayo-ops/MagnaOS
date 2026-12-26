---
name: "devtank-cell-swarm"
description: "Build, check, and fix a whole software system, spec first and reuse first, with a swarm of identical AI cells, adapted from the thinktank cell swarm (Buehler, 2026). The specification (mockup, coverage document, architecture document) is the yardstick; the bench is real code that runs (builds, tests, browser checks, screen matches); a gap finder turns whatever is missing into the next round's work. Seven software gates: inventory, contracts, slice, design, build, harden, release. Cost and speed rules are built in. Use it when the user says \"devtank\", \"dev swarm\", \"build the whole system with the swarm\", or asks to resume or check a devtank run."
---

# Devtank Cell Swarm

A think tank made of cells. One idea goes in. A swarm of identical cells works on it for many
rounds: they run experiments, leave each other notes, and each cell slowly becomes a specialist
because of what it did and what survived checking. The swarm moves the idea through seven gates,
from "is this even new" to a production package. Every gate ends in a sealed exam the cells never
saw.

You are the **orchestrator**. You run the state machine, dispatch cells and referees, and report.
You never write a candidate and never judge one. If you do, the bench stops being the judge and
your context fills with content it should not carry.


## Devtank: what changes from the thinktank

This skill is the thinktank cell swarm pointed at software. Everything below this section still
applies, with these changes. Where they conflict, this section wins.

**The yardstick is the specification.** For AURORA OS that is the mockup (Design Master v1), the
coverage document, the architecture document and the decision register. Nothing is built on an
open decision in the register: a cell that meets one writes it as a note marked DECISION, the
orchestrator adds it to the register, and only that track waits.

**The bench is code that runs.** Builds, unit and integration tests, browser checks (Playwright is
installed), screen matches against captures of the mockup, licence scans, and the gap finder.
Reading alone settles nothing. Hardware that is not here (GPU, KVM, Incus) is mocked until the
real server exists, and every result says whether it ran on a mock.

**The gap finder.** `scripts/gapfind.py` (or the run's own copy) lists every feature of the
specification and marks it covered, partly covered, or missing in the current master. Its output
becomes the scorer's input every round, and the missing items become open questions, so gaps are
found and fixed without anyone asking.

**Masters are git.** From G2 on, the master is a branch in the project repository. The merging
cell combines accepted changes; it counts only when the full test suite passes on it. Accepted
masters are committed and pushed to the development branch only, never to main, and no pull
request is opened unless the owner asks.

**Roles keep their keys but do software work:** EXP is the builder, MICRO the inspector, THEO the
architect, PRED the verifier (tests first).

**Decisions.** The 10-minute auto-decision covers only reversible technical choices inside the
run. Product decisions always go to the owner through the register.

## Spec Kit: the spec layer (from G2)

Spec Kit (`vendor/spec-kit/templates/`, MIT, GitHub) gives every feature its own specification,
plan, and task list, so cells build against something sharper than one feature list.

- **Constitution, once per run, before G2.** The orchestrator writes `RUN/bench/spec/constitution.md`
  from `vendor/spec-kit/templates/constitution-template.md`, filled with the project's working
  rules (for AURORA: CLAUDE.md, the brand rules, the owner's standing orders, adopt first, every
  app operable by asking, one safety gate). It is part of every packet's starting text.
- **One folder per feature:** `specs/<feature id>/spec.md`, `plan.md`, `tasks.md`, made from the
  templates. At G2 the master is the set of specs and contracts; at G3 to G5 each feature's
  `tasks.md` is the source of open questions, and an unchecked task is a gap.
- **Converge every round.** The scorer follows `vendor/spec-kit/templates/commands/converge.md`
  per feature it touched: does the code meet the spec, and what is left. Its "what is left" joins
  the gap finder's list. A feature is done only when converge reports it converged and its tests pass.
- **Checklists become lab checks.** `checklist-template.md` is how lab checks are written for G2 on.
- **Analyze is the inspector's tool.** `commands/analyze.md` (consistency across spec, plan, and
  tasks) is the first thing an inspector cell runs on a feature.
- **Bug fixing at G6.** Regressions follow Spec Kit's bug process: assess the cause, scope the fix,
  record the verification.
- The `specify` command line is optional: the templates are enough, and they work offline.

## Reuse first: nothing is missing until it was searched for

reuse-first (`vendor/reuse-first/`, MIT) searches GitHub for projects that already do the job,
ranks them by activity, popularity, and licence, leaves out unlicensed and copyleft projects, and
reads the best one's architecture. It reuses structure and ideas, never source code.

- **Rule.** No row of the gap matrix may stay "missing", and no AURORA service may be written from
  scratch, until a reuse-first search for it is cached. `gapfind.py ... --reuse RUN/bench/reuse`
  reports such rows as "unsearched", and the scorer treats them as not yet judged.
- **Pay once.** The orchestrator, not the cells, runs
  `python3 scripts/reusecheck.py RUN/bench/reuse-queries.json RUN/bench/reuse` after each settle,
  for new missing or partial rows only. It writes one cache file per feature and never re-fetches.
  Cells read the cache. GitHub allows about 10 searches a minute without a token; the script waits
  out a rate limit once and records any error instead of guessing.
- **Queries** are 2 to 4 words, the way a repository describes itself ("video conferencing server",
  "meeting bot"), 1 to 3 per feature, kept in `RUN/bench/reuse-queries.json`.
- **A good find is a pathway.** Record it with `pathway --add`, then a builder cell checks it on the
  bench (licence file, does it run, does it fit the contracts) before anything depends on it.

## Trove: later, on the real server

Trove (MIT) searches projects, papers, MCP servers, and templates with no model cost per search,
but it needs its own Postgres with pgvector and crawlers running around the clock to build its
index. Run it on the real server as a bench service once one exists, and point reuse searches at
it as a second source.

## Bench hygiene (learned in devtank run 1)

- Run toolchain commands from outside the shared clones. A `cargo --version` inside a clone with a
  `rust-toolchain` file made rustup download a whole toolchain. Packets say so.

## Lessons from devtank run 1 (G1 to G3 on AURORA OS)

Measured: about 1.2 million tokens and 10 to 20 minutes per round of 6 cells on the mid-size model; G1 took 5 rounds, G2 5, G3 4 or more. Merge cells are the long pole (30 to 90 minutes).

1. **Map every sealed check to a visible sibling before sealing.** G2 scored 92 on validation and 2 of 7 on the exam because the sealed set tested kinds of work no visible check named. G3 was sealed with a sibling for each and the gap closed. `seal` also needs at least as many sealed checks as validation checks.
2. **Only the merge cell submits a MASTER.** Never write "fold it into the MASTER" in an open question for other cells: in one round four of six cells each submitted a whole master. Write other questions as "send one change with its test".
3. **Give each open question to one cell.** Duplicate pairs happened three times (settings defaults, clearance, theme test). Until the script deals questions one per cell, say in the question which cell role should take it, or keep questions to distinct areas.
4. **Set the lead before the scorer reads.** The referee marks a LEAD master; run `lead` right after `settle`, then append a one-line note naming the lead to the scorer packet, because `settle` writes the packet first.
5. **Check the master before every exam.** The newest master lags its fixes by one round. Before `gate --open`, list the last round's accepted fixes and confirm each is in the lead; if not, run one merge round. After a failed exam no review is "due", so add the merge job to every packet in the same words instead of `gate --defer`.
6. **Write a complete constitution before G2 and treat it as owner-locked.** Two cells spent their turns rewriting it; cells propose changes as a note, not a candidate.
7. **Run the gap finder with `--roots`, `--reuse`, and `--strict` at gates,** and put the exact command in the charter, or covered rows look unproven.
8. **Product decisions found mid-run go to the owner's register, and the work goes on behind a setting.** When cells disagree on a policy (for example how a person may answer a worker's own request), ask the owner, and have cells build every option behind one setting with the current behaviour as default, so the answer is a one-line switch.
9. **Long checks need long timeouts.** A contract check that re-runs tests per planted break took over 5 minutes; give it 40.
10. **Pre-cloning and cached reuse searches paid off**; clone only missing rows' top candidates and keep clones out of git.

## Cost and speed rules (owner's standing order: cut cost without lowering quality; speed is paramount)

1. **Pay once for shared work.** The orchestrator clones every adopted repository once, shallow,
   into a read-only bench cache before round 1, and builds what can be built once. Cells read the
   cache; they never clone or install on their own.
2. **Scripts check before models do.** Anything a script can decide (tests pass, licence found,
   feature present, screen matches) is decided by a script in the bench. Referees re-run those
   scripts and spend their reading only on what scripts cannot judge.
3. **Right-size the models.** Cells run on the faster mid-size model (one model for all cells, as
   the method requires). Referees, the merging cell's referee, and examiners run on the strongest
   model, because they protect quality.
4. **One candidate per cell per round,** small and focused: a changed function with its test,
   never a whole rewrite. Short packets: the trunk keeps 20 lines, genomes 8.
5. **Rolling window = processor cores plus two.** Start the merging cell first.
6. **Calibrate before scaling.** First run: 6 cells, about 4 rounds on G1. Report the measured
   cost and time per round, then scale to 12 only where depth pays.
7. **Cap rounds per gate at 12** unless the owner asks for more; defer a review only when the
   last round's fixes are not yet in the master.
8. **Reuse, do not redo.** Canon from passed gates, the shared clone cache and the test suite carry
   forward; nothing is rebuilt from scratch between gates or sessions.
9. **Film is short.** One brief narrated explainer per run, at the end.
10. **Measure every round:** tokens, minutes, accepted entries, gaps closed. Cut what does not move
    the gap count.

## Where this comes from, and what must be preserved

Source: Markus Buehler (MIT), "By Their Own Making: Shared Representations, Emergent Capabilities,
and the Discovery Regime in Science", preprint, December 2026. 128 identical copies of a small
model, a physics simulator for metals, one shared whiteboard, 48 rounds. The copies specialised
into four jobs and jointly wrote a stress law with 0.98 GPa error on 280 unseen crystals, against
6.89 GPa for the textbook formula. It is a single-seed preprint, not peer reviewed. Treat it as a
design to copy, not as settled science.

The paper's ablations say which parts carry the result. Keep all of them:

| In the paper | In this skill | What happened when it was removed |
|---|---|---|
| Identical copies of one frozen model | Every cell gets the same packet text and the same model | - |
| A physics simulator the copies query | **The bench**: anything executable that returns ground truth | A model 8x bigger that only read data had 10x the error of a small one that ran experiments |
| Shared whiteboard of structured notes | `board.json`, entry files, and short notes between cells | Law discovery fell to near zero |
| Shared trunk, re-compressed every round to 20 modes plus 4 new | `trunk.md`: the 20 most valuable accepted entries plus 4 open slots, rebuilt every round | Private adapters only, no shared part: worse than a blind guess |
| Private rank-8 adapter trained on the copy's own accepted work | **Genome**: at most 8 private lines per cell, each earned from an accepted entry | One shared brain for all: less than half the score |
| Role = argmax(own propensity x scarcity on the board) | The same rule, computed by the script each round | Hand-assigned roles came close in short runs; clones without roles did far worse |
| Accept only what is non-redundant and improves cross-validated fit | **Referee**: reproduces the evidence, screens duplicates, scores gain against hidden validation checks | - |
| Prune terms that stop helping, with a one-round grace | Caps and staleness pruning each round | Unpruned run scored clearly lower |
| Law tested on a locked set of 280 unseen crystals | **Sealed checks** per gate, stored locked, opened only at the gate review | - |
| Deep run (128 x 48) beat wide run (256 x 32) | Prefer more rounds over more cells | 6-round runs were "still warming up" |

One real difference. The paper's cells rewrite their own weights. These cells cannot. The genome
file is the stand-in: small, private, earned, and re-read every round. It is weaker than a weight
change. Say so if the user asks how exact the copy is.

A correction to the popular telling: nobody assigned jobs, but the four roles themselves
(experimenter, microscopist, theorist, predictor) were written by people as four prompt templates.
What emerged was who took which role and in what proportion (60 / 12 / 48 / 8 of 128).

## Requirements

- Python 3.8 or later. The script uses the standard library only.
- A subagent tool (Agent or Task). Each cell must be a fresh subagent with no shared context;
  that is what keeps cells independent. Without one, see "No subagents" below.
- Subagents cannot start subagents of their own. A round cannot be handed to a helper: the
  orchestrator dispatches every cell, referee, scorer and examiner packet itself.
- A run folder that will still exist next session. In order of preference: a folder on the
  user's computer, a repository, the working directory. If none will persist, `pack` the run at
  the end of every session and send the archive to the user.

All commands: `python3 <skill-dir>/scripts/swarm.py <command> <run-folder> [options]`.
When in doubt run `status`; it prints where the run is and the next action.

## Size

Default: 12 cells, up to 48 rounds per gate. One round costs one subagent per cell plus one
referee per 8 candidates. Tell the user the scale in those terms before the first round
(for example "12 cells, so about 14 subagent runs per round").

- Smoke test: 6 cells, a few rounds. Expect little; the paper's short runs had not warmed up.
- Standard: 12 cells. Deep: 16 to 24 cells.
- When budget is tight, cut cells before cutting rounds. Depth is what paid off in the paper.
- Use one model for every cell for the whole run. A stronger model for referee and examiner is fine.
- Real cost, measured on two runs of 12 cells. One round (cells, referees, scorer) took 12 to 25 minutes while the cells did light calculation (ground and model gates, 2 processor cores, 8 GB) and 1.5 to 2.5 hours when they built and simulated (design and build gates). One cell used 150 to 260 thousand tokens, so one round cost about 2.5 million. Rounds per gate: 4 for a ground gate, 12 or more for a model gate before it had a merging cell, 9 to 18 for a build-type gate. Give the user these numbers when they ask how long, and offer a per-gate round cap (for example 6) if they want it faster; a cap trades time for more open risks in the package.

## Phase 0: frame the idea

```
python3 scripts/swarm.py init RUN --idea "one sentence" [--cells 12] [--rounds 48]
```

Then fill `RUN/charter.md`. It is the shared starting point every cell reads every round, so it
must hold the real idea, not a placeholder. The sections that decide whether the run is worth
anything:

- **Claim**, with "it is wrong if". A claim that cannot fail gives the swarm nothing to test.
- **Bench**. List what can actually be executed here: code, numerical simulation, first-principles
  calculation, CAD and geometry checks, public data sets, a prototype build. Say what counts as an
  experiment for this idea. Say what cannot be tested here and needs a person or a physical test.
  If the bench is empty, stop and tell the user: a swarm that can only read will produce confident
  prose, which is the failure the paper measured.
  List the hosts the machine cannot reach (seen blocked: several UN and World Bank sites, one
  medical archive, parts distributors) so cells go to another source at once and say which
  numbers rest on secondary pages.
- **Yardstick**. The one basis every pass or fail is judged on: the benchmark the idea must beat,
  how it is computed (usage or load basis, cost basis), and where each number comes from. Fix it
  before round 1. Three rules learned the hard way: the benchmark must not be one of the candidate
  answers (a shipped fuel that was both benchmark and candidate "passed" by beating itself); say
  what counts as demonstrated, and require calculated or projected values to be labelled (one exam
  check failed twice on labels alone); and a script on another basis converts to this one before
  it states a verdict. Left open, twelve cells choose twelve bases: in one run the same "2 times
  the benchmark" bar ranged eleven-fold between scripts until the charter fixed it.
- **Kill criteria**. The findings that end the idea. Write them about the outcome, not about one method: "no physical law allows X at any efficiency" ends an idea; "today's lasers reach only 41%" ends a pathway and names a target.
- **Outcome and pathways**. The outcome wanted with no method in it, the assumptions marked as law or habit, the laws that bound the outcome, and the first pathways. See "Alternative realization: a failed method is not a failed idea".
- **Vocabulary**. Shared terms. Cells that use words differently cannot build on each other.

Draft the charter from what the user gave you and show it in your first report. Ask a question
first only if the claim or the kill criteria cannot be inferred; a wrong charter wastes every
round after it. Decline ideas whose production would cause serious harm.

**A second run on an idea that already had one**: copy the first run's model with every module it imports into the new run's bench and test the import from an empty folder before round 1 (one round was lost to a missing module). Put the first run's verdicts in the charter as known ground, so no round is spent finding them again. The final report and the film then cover both runs: see `film/FILM.md`, "One film for two runs".

**When the order is to search widely or to invent** ("examine everything", "find a new way"): keep one open question of every round for a new candidate, worded so that each cell must bring one it has not seen on the board, with a named source for every number it uses and the one test that would kill it. Without the named-source rule the invention slot filled with thin entries that the referee could not check. Record every dead candidate with the number that killed it; the list of what does not work is part of the product. At the end say plainly whether anything new was found. In the power-beaming run about 45 candidates were proposed and every one was a combination of known physics.

### Write and seal the checks for the gate

Before any cell works on a gate, write three lists of checks for it and seal them. Writing them
first is the point: checks written after seeing the answer always pass.

```json
{
 "lab": [{"check": "States the governing load case and its magnitude for a 6 m span"}],
 "validation": [{"check": "Predicted peak stress is within 15% of an independent FE run for span 8 m, rise 2 m",
                 "how": "re-run the FE script with these inputs"}],
 "sealed": [{"check": "Prediction holds within 15% for a geometry outside the fitted range (span 14 m, rise 2 m)",
             "how": "independent FE run", "pass_if": "error <= 15%"}]
}
```

- **lab** (3 or more): visible to cells. They show what kind of answer is wanted.
- **validation** (4 or more): referee only. The referee scores the swarm against them each round.
- **sealed** (at least as many as validation): opened only at the gate review. Make these the
  hardest and the least like the lab checks: cases outside the range the swarm worked in, because
  an idea that only holds where it was fitted is not ready.
- Every check must be something an examiner can test with evidence and answer pass or fail.
- Give every sealed check a fallback case ("if no such published case exists, test this one instead"). A check that asked for a second published link at ten times the range failed as "cannot be tested" because none exists in print; a set written as siblings of the validation checks, each with a fallback, passed 10 of 10 on the first try.
- **For a search claim ("find one idea that passes these screens") write the lab checks so the cells see four demands from round 1**, because cells do not volunteer them: the lead's own effect measured on the real target case (source, sample size, how many independent groups); the device's own emissions and voltages against a published safety limit; a cost comparison against every named incumbent per unit of benefit, not per test; a ranked shortlist (lead, second, third from different fields) with every screen number. In the impact run each of these was found missing only at an exam, one exam apart.
- Give every sealed check a sibling in validation: the same kind of test on a different case. Before sealing, map each sealed check to its sibling; a kind of test that exists only in the sealed list is a kind nobody told the swarm to build, and the score then misleads. Seen twice: a build gate scored 92 on validation and 2 of 7 on the exam (the sealed list tested drawings, fault logging and an executable procedure that validation barely touched); a model gate scored 93 and 4 of 8 (only the sealed list asked for in-between cases, other input ranges and stated limits).
- Write sealed checks against the swarm's own stated basis ("an independent product of the stage set the model names reproduces it"), not against fixed numbers from an earlier gate. If you later change the yardstick or the central case with `frame --amend`, the old sealed list may test the basis you just retired: seal a fresh list in the same step. One exam try was lost to a check that compared the model with earlier-gate values after the charter had moved the central case.

- Let at least one lab check show the generality wanted ("works away from the reference case and
  says where it stops being valid"). Cells build for what the lab checks show and no further.

```
python3 scripts/swarm.py seal RUN --from checks.json     # locks them and deletes checks.json
python3 scripts/swarm.py frame RUN                        # freezes the charter, opens the gate
```

- A money or size target: say in the charter whether it must hold at central values or may use every input at its ceiling, and write the sealed check to that reading. In the Resonance business run the stop rule turned on this one sentence.
- Market claims, from round 1: every share is one named vendor's revenue over a sourced market (never a top-five total, never an assumed share), every market is counted once, and the customer's payback is stated. Without these, a family value in the Resonance run fell from 1.04 bn to 0.45 bn between rounds 7 and 9 as the inputs were sourced.
- When you amend the claim, re-read the old one so that no route it allowed is dropped by accident. The Resonance run lost its company-value route for two rounds this way.

## The round loop

```
plan  ->  dispatch cells  ->  collect  ->  dispatch referees  ->  settle  ->  dispatch scorer  ->  score
```

1. `plan RUN`. The script assigns each cell a role from its own record and the need on the board,
   rebuilds the trunk, and writes one packet per cell. It prints the packet and output paths.
2. **Dispatch every cell packet to its own fresh subagent, all in one message so they run in
   parallel.** Use exactly this prompt and nothing more:

   > Read the file `<packet path>`. It is your complete brief. Follow it exactly and write your
   > submission to the path it names. Reply with one line.

   Do not add hints, summaries or encouragement. Cells must start from identical text; anything
   you add is a job you handed out.

   Cells run real simulations, so the bench machine's memory and processors are shared. Keep a
   rolling window: start as many cells as the machine has processor cores plus two (at least 4),
   and start the next cell each time one writes its submission. More than that does not finish
   sooner; the simulations only queue behind each other, and a machine that runs out of memory
   kills cells. This window is a hard rule: 12 cells started at once on 2 cores and 8 GB had a
   process killed for lack of memory in the first round with real numerical work, and that round
   took longer than two windows of 6. A subagent that answers "started in the background" has
   not failed; its result arrives later, and only its output file counts.
   Each packet tells the cell the core count and a time budget per run
   (`run_seconds` in `run.json`, 120 by default); raise it only for a gate that needs fine
   resolution. Subagents may return before they are done; wait until every `out/cNNN.json`
   exists, or 25 minutes have passed since the last cell started, before `collect`. A cell that
   answers after `collect` is not lost: its submission is picked up by the next round's
   `collect` in the same gate.
3. `collect RUN`. Validates submissions, updates genomes (unearned lines are dropped), posts notes,
   screens duplicates, queues anything that needs a person, and writes referee packets.
4. **Dispatch each referee packet to a fresh subagent** with the same one-line prompt. A referee
   must not be a cell from this round. Referees see the hidden validation checks and no author
   names. They must reproduce evidence themselves; "could not check" counts as not reproduced.
5. `settle RUN`. Applies verdicts, credits cells, prunes, rebuilds the trunk and writes one scorer
   packet.
6. **Dispatch the scorer packet to one fresh subagent** with the same one-line prompt. The scorer
   sees the whole board after the verdicts, scores it against the hidden validation checks and
   writes the open questions. Referees do not score: each sees only its own batch, so a referee's
   score runs a round behind.
7. `score RUN`. Records the score and open questions, writes `rounds/rNNN/summary.md`, and prints
   the summary and the next action.

A cell that sends nothing or sends broken JSON is simply idle that round. Do not repair its
submission; continue.

What to read, to keep your own context small over a long run: the printed output of `score`, and
`status`. Do not read packets, submissions or bench folders unless something is broken.

Your context is the limit: every subagent reply and its completion notice cost about 1,000 tokens of it. Dispatch every cell, referee, scorer and examiner in the background, then wait for the output files with one shell loop (for example `ls RUN/rounds/rNNN/out | grep -c json`), never with foreground calls.

### How cells differentiate

Each round the script computes, per cell, `propensity x scarcity` for the four roles and gives
the cell the highest. Propensity is tempered (square root) so that need on the board can outvote
a cell's habit; without that, the first role a cell wins in crowds out theorists and predictors. Propensity comes from the cell's accepted work in each role and fades if it
stops winning; a rejected attempt loosens it. Scarcity comes from the board: few probes raise the
call for microscopists, unexplained data raises it for theorists, untested laws raise it for
experimenters, laws without a recent forecast raise it for predictors. Nobody assigns roles.

The script also deals the open slots out across the cells, a different slot for each cell where
there are enough, and reshuffles every round. This is not a job assignment: it only stops every
cell answering the same open question in the same round, which in the first live run made half
of each round's candidates duplicates.

`diverge RUN` reports how far the swarm has differentiated and runs a probe: can a cell's
specialty be recovered from its private genome alone. This is the analogue of the paper's
finding that a cell's role could be read from its weights 94% of the time. Run it at each gate
and include the numbers in the report. If cells are not differentiating after about ten rounds,
the referee is probably accepting almost nothing or almost everything; check the acceptance rate.

## Gates: concept to production

| Gate | Name | The swarm is pointed at |
|---|---|---|
| G1 | GROUND | What is known, what is new, the hard constraints, the exact gap |
| G2 | MODEL | A model of the idea that predicts and can be wrong |
| G3 | PROOF | The model's predictions tested on cases it was not fitted to |
| G4 | DESIGN | A complete design: architecture, specification, components, cost, test plan |
| G5 | BUILD | The thing built as far as the bench allows, tested against the design |
| G6 | HARDEN | Real-world failure: safety, regulation, cost at volume, supply, operations |
| G7 | PRODUCTION | The production package: build files, ordered execution plan, runbook, evidence, open risks |

G2 to G7 end in one artifact (model, proof file, design document, build record, hardening file,
production package), not in a list of findings. At G3 the artifact is the model with its proof: `model.py`, repaired
wherever a test showed it wrong, and `ledger.md` beside it with one row per prediction tested (measurement and
source, the model's value, the tolerance set beforehand, pass or fail, and whether the row was used to repair the
model or held out). From the second round of such a gate the script
gives one cell per round the master slot: merge every accepted entry of the gate into a single
document, settle disagreements by evidence, and submit it as a candidate titled `MASTER ...`.
The newest accepted master leads the trunk, and the scorer gives a check full marks only when
that one document meets it. Without this the board fills with correct fragments that disagree
and the score stalls (seen at 56 for two rounds with 24 entries accepted). G2 was added to this
list after a run in which seven cells each submitted a complete "model version 3" in the same
round: every copy reproduced, the copies disagreed, and the score sat at 79 for three rounds. At
G2 the master is one script, `model.py`, with a short report; the other cells send a changed
function with its test, never a whole model. The verdict itself did not move during those rounds,
so a stalled score is a merging problem before it is a physics problem.

Cells, genomes and specialties carry through every gate. When a gate passes, every entry still
active is frozen as canon in `gates/Gn-canon.md` (none is dropped) and the board starts empty
for the next goal.

`score` announces **GATE REVIEW DUE** when the validation score reaches 80 or the gate's round
budget is spent. Then:

1. `gate RUN --open` writes the examiner packet (`gates/Gn-examiner-packet.md`: the sealed checks,
   the list of every active entry, the canon of earlier gates) and prints its path. Do not read
   the packet; the sealed checks have no business in your context.
2. Dispatch ONE fresh subagent as examiner (not a cell, not a referee of this gate) with the same
   one-line prompt as for cells, pointing at the packet. It tests each check itself, marks pass
   or fail with a reason, checks the charter's kill criteria, and writes `gates/Gn-examiner.md`
   ending in `RESULT passed=K total=N killed=yes|no`.
3. `gate RUN --passed K --total N --report FILE` (add `--killed` if a kill criterion was met).

While the examiner runs, draft the next gate's checks file so it can be sealed the moment the gate passes or is carried forward.

At merge gates (G2 to G7) the newest master lags the fixes by one round, by construction: the merging cell works in the same round as the cells that write the fixes, so fixes accepted in round N reach the master in round N+1. Plan one merge round before every exam: when the score makes a review due, check whether the last round's accepted fixes are in the leading master, and if not, `gate --defer` and run one more round before spending a sealed try. Plain searches that caught real staleness: current-state sections that still name a withdrawn part, netlist or procedure version; titles that name a superseded procedure; fault rows that expect behaviour the program no longer has; a benchmark, loss list or limit that an accepted patch of the last round replaced.

The merging cell is the slowest cell of its round (30 to 37 minutes against 2 to 10 for the others, with 50 to 70 tool calls). Start it first, in the background, and do not `collect` while its work folder is still changing, even past the 25-minute mark: the round exists for its merge.

- **Pass** (75% of sealed checks, no kill criterion): canon is frozen and the next gate opens.
  Write and seal the next gate's checks, then `frame`.
- **Fail**: the run returns to rounds. Tell the cells where the answer is weak with
  `openq RUN "..." "..."`, in your own words. Never paste check text; once cells have seen a
  check it measures nothing. A question must be complete in itself, since a cell sees
  only its own. After two failures on the same sealed set, the set is spent: write
  and seal fresh checks.
- **A fresh set after a spent one keeps the count and the hardness.** Test the same kinds of thing on different cases. Never add easier checks: with ten checks failing on the same three core facts, two more easy ones would have passed a gate at 75% (impact run, December 2026; not done). `seal` on a gate that is already framed is followed by `plan`, not `frame`.
- **When the failing checks are facts about the lead, change the lead, not the checks.** A gap in the work (no safety limits computed, no priced parts list) closes in one round of open questions. A fact (the impact is a quarter of the line, the effect was measured once, a cheaper tool exists) does not close by searching harder. Point the open questions at other candidates or other fields, send the user an interim report that does not pause the run, and let the stop rule decide.
- **`openq` replaces unless you pass `--add`.** Plain `openq` overwrites all open questions (at most 4, each up to 900 characters), including the ones the scorer just wrote. A question over 900 characters is refused and nothing is changed: count the characters before you send, and keep the order ("submit it as MASTER") in the first sentence, not the last; `openq --add` keeps the scorer's and puts yours in front. If you wipe them by mistake mid-plan, roll back: drop the last role from each cell's `state.json`, set round, gate_round and phase back, delete the new round folder, re-set the questions, re-plan.
- **Carried forward (owner decision)**: when a sealed set is spent and the remaining faults are narrow, the user may decide to carry the gate forward instead of writing fresh checks. Then freeze every active entry as canon in `gates/Gn-canon.md` under a heading "NOT PASSED, carried forward by owner decision", list the exam scores, what passed and the open risks, clear the open questions, move `gate` to the next index with phase `frame`, add a line to the charter naming the leading master and its open risks, and `frame --amend`. Do the freeze and the move with one command, `gate RUN --carry "first open risk" "second open risk"` (one argument per risk); never edit `run.json` by hand. The open risks must be listed in the next gate's charter line so they get closed there, and in the final package. State a stopping rule to the user before a long gate (for example: two failed exams on narrow faults, then carry forward) so the decision is theirs in advance; if they give none, the default rule is exactly that.
- **Killed**: the run closes. A clear, evidenced "no" is a result. Report it as one. But first check what the kill criterion is about. If it kills one method while pillars 1 and 3 hold for the outcome, it is not a kill of the idea: mark the pathway dead, do not pass `--killed`, and turn the run to other pathways (see "Alternative realization"). `gate --killed` is refused in that case unless every pathway is dead by a law of nature or the owner said to stop.
- **Partly killed** (a kill criterion retires the central claim but not the whole idea): this is not a reason to carry on. Apply "The purpose test" at once.

To review a gate early, use `gate RUN --force --open`. To put a due review off for one round (for example a late submission holds the better master and is only picked up by the next `collect`), use `gate RUN --defer "reason"`; a sealed set has two tries, so do not spend one on a state you know is behind. Before opening a review at a master gate, check the leading master yourself with a few plain searches (leftover internal labels, values the swarm withdrew, two lists that should be one) and defer if the faults the last round fixed are still in it. In the round after a deferral or a rejected merge, the script names the repairs to apply in the merge brief, asks the other cells for a `CHANGES.txt` list, and gives the merge job to two cells instead of one.

- **At a merge gate the first round's score is not a signal**: no merged document exists yet (25 and 45 in two runs, then 60 and 70 once a master was accepted). Do not change course on it.
- **Name a master from its entry file, never from memory.** Read `board/entries/<id>.md` for the work folder before writing a master's path into the charter or a question; a rejected twin with an almost identical title was named once and had to be corrected in every packet.
- **The deferral reason travels.** `gate --defer "reason"` stores the reason, and the next round's merge brief names it as the first repair. Write the reason as the repair you want ("the model must answer at any distance, not only at its fixed cases"), not as a status.
- **Two masters accepted in one round**: the script cannot tell which is better when their gains are equal, and twice it led with the wrong one. Read the referee's note (it is asked to mark one with "LEAD"), then run `lead RUN <entry id>`. The merge brief, the trunk, the scorer and the examiner all follow that choice.
- **A repair the merge cell skips twice becomes a job of its own.** Make it open question 1, written as one job that ends in a full master ("ONE JOB: build X into the master and submit it as MASTER"), so that several cells do it in the same round. Three rounds were lost while the merge cell kept the big repair for later.
- **Before the exam at a model gate, ask the model three things off its own rows**: a distance, a size and an input that lie between its fixed cases. A model that refuses, or prints the same answer whatever the input, is a table and will fail (first exam of the power-beaming run: 7 of 11). Defer and make "answers anywhere inside its stated range" the repair.

## Running for a long time

The run folder holds everything. Any session resumes with `status` and continues from the phase
it prints. Nothing lives in conversation memory, so losing context costs nothing.

- **Within a session**: keep running rounds (see "Autonomy" below: no stop waits more than 10 minutes for the user). Stop only when a gate review needs fresh sealed
  checks you cannot write without the user, a kill criterion is met, the needs-a-person queue
  blocks the gate, or the user's budget is reached. Do not pause to ask whether to continue.
- **Your own context is the limit**: every subagent's reply lands in your context. At 8 cells
  expect about 5 rounds before it fills. You do not stop for that: see "Context handover" below.
- **Across sessions**: if a scheduling tool is available, set up a recurring scheduled task with
  a standalone prompt such as: "Resume the Thinktank Cell Swarm run at `<absolute run path>` with
  the thinktank-cell-swarm skill. Run status, then run rounds until 6 are settled or a gate
  review is done, then report." The run folder must be somewhere that session can reach.

- **Fix the frame, not the answer**: when accepted entries disagree because they stand on
  different bases (benchmark, load, cost basis, which script is "the" model), more rounds do not
  settle it. Write the basis into `charter.md` and record it with `frame RUN --amend "reason"`.
  This is the orchestrator's job and it is not judging a candidate: you choose the yardstick,
  never the result. Name every such decision in the next report so the user can overrule it, and
  record it with `decide`. Your own charter rules can be wrong too: when an accepted entry
  contradicts a number or rule in the charter, correct the charter in that round. One yardstick
  rule counted cable converter stations on top of a built cost that already included them; cells
  proved it in round 7, the charter kept it, and the exam failed on it in round 15.
- **Stalls**: after three rounds with nothing accepted the script switches to two exploration
  rounds, in which cells are told to leave the kept lines and attack open slots or contradict
  the trunk. This mirrors the paper's finding that the shared arm consolidates while the private
  arm explores. If the run stalls again straight after, the bench is too weak for this gate or
  the checks are unreachable; report that instead of burning rounds.
- **Needs a person**: candidates that need a physical test, a purchase, a permit or an expert go
  to `needs_human.md` and are never counted as proven. List them in every report. When the user
  brings a result back, write it into the Bench section of `charter.md`, then record the change
  with `frame RUN --amend "reason"` so every cell sees it from the next round.
- **Server restarts stop running subagents.** In a hosted session the worker can restart several times a day; every cell, referee, scorer or examiner running at that moment stops with no output. The run folder is intact: run `status` first. Sometimes the stopped agents are resumed automatically and report back within a few minutes; sometimes nothing happens until someone sends a message, which can cost hours. Defences: (1) whenever your turn ends with work outstanding, schedule a self-check into this session 15 minutes ahead with the session's own delayed-message tool (not the in-session cron tools, which die with the session); the check runs `status`, lists which `out/cNNN.json`, `verdicts-N.json` or `score.json` files are missing, resumes stopped agents, appends any new learning with `learn` and schedules the next check; (2) if a stopped agent has not reported after a few minutes, resume it by sending a message to its agent id (it continues from its saved transcript) rather than starting a fresh one, telling it that scratch files in /tmp may be gone; dispatch a packet again only if its output file is still missing after that; (3) a background shell the cell left running is handed back to you: tell the resumed cell where its output file is.
- **Side stores go offline.** The user's computer, notes vault or other connected stores can disconnect mid-run. Write every learning, decision and report into the run folder first (`learn`, `decide`, the gate files), then copy it outward; if the outward write fails, say so in the report and retry at the next gate.
- **Disk**: cells write large scratch folders to /tmp. Check free space each round (`df -h /`). Below about 5 GB, delete /tmp entries older than an hour (never the session's own `claude*` folders); one run freed 28 to 48 GB this way. A full disk kills cells mid-run.
- **Subagent mode**: start at most five background subagents in one message; a sixth is often refused ("cannot be started in this session right now") and then runs in the foreground, where it blocks you for 13 to 36 minutes and the user hears nothing. If a start is refused, wait for a running one to finish and start it then. Use background off only as a last resort, and send the user one plain line first saying what you are waiting for and for how long.
- **Usage limit reached** (the account's own limit, an error that names a reset time): this is not a cell failure and another model does not help. Tell the user at once with the reset time, stop dispatching, and schedule one retry after the reset. One run stopped for 18 hours without a word because the error ended the session.
- **Rival fixes**: from the build gates on, two cells often submit fixes to the same file that each refuse to apply after the other. Expect a later cell to submit a join script; give the merge cell that job explicitly in the open questions when you see two accepted rivals.
- **Hand-over**: `pack RUN` writes one archive of the whole run. From the build gates on, cells copy large folders into their work folders and a run can reach several gigabytes; `pack RUN --light` leaves the bench folders out and keeps the state, board, rounds, gates and `package/`, which is the archive to send a person. While the run is small, send the full archive instead:
a 31 MB run packed to under 10 MB at round 14, and only the full archive lets someone re-run the
scripts. Pack and send at every gate, passed or failed, so that a lost session loses nothing.

## The purpose test: three pillars every idea is judged on

These are the owner's words (21 December 2026, evening). Use them unchanged in the charter, in reports and in the film:

1. **Transformative Impact**: Does the idea have the potential to create significant impact and fundamentally change existing paradigms?
2. **Scientific and Technological Feasibility**: Is the idea scientifically sound and technologically achievable?
3. **Commercial Value and Market Opportunity**: Does the idea present significant commercial value, market potential, and scalability?

Each pillar gets one of three verdicts, with the reason in plain words: **met**, **not met**, or **open** (not yet known; say what would settle it).

**What each verdict leads to.**

- **Pillars 1 and 3 met, pillar 2 open or failing by the method tried**: this is precisely where the think tank is expected to shine. The run does not stop and is not closed. It searches for a fundamentally different way to realize the same idea (next section). `purpose` prints REALIZATION SEARCH.
- **Pillar 1 or pillar 3 not met**: the idea has lost its purpose. Stop the rounds and put the decision to the owner. `purpose` prints STOP and `plan` refuses a new round until he has decided.
- **Pillar 2 not met**: allowed only when a law of nature is shown to rule out every pathway on the list. The script refuses it while any pathway is untested or failed only by method. Then stop and show the owner the constraint.

How to read the pillars:

- **Pillar 1 is about potential.** Ask: if this worked, how large would the effect be, and which existing ways of doing things would it change? Do not mark it down because it does not work yet; that belongs to pillar 2.
- **Pillar 2 is judged for the idea, not for one method.** The idea is the outcome wanted. A method is one way to get there. "Scientifically sound" asks whether any pathway to the outcome stands on science that holds; "technologically achievable" asks whether that pathway can be built. One pathway shown credible is enough for "met". A pathway that failed says nothing about the others.
- **Pillar 3 is about whether the market exists and how large its potential is.** Find the market the idea would serve, give its size and growth with a source, and judge that. Never score it on whether the idea can be sold today, or on whether the owner could enter that market: that is his judgment.
- **No verdict may rest on what the owner can or cannot do.** His means, access, partners and appetite are his to weigh. State facts about the idea and the market, and leave that judgment to him.

Passing the stage tests is not the goal. A run can pass every test on an idea that no longer meets pillar 1 or pillar 3, and then every round is waste. One run retired its central hypothesis at stage 2 (water does not keep a memory), noted it in a status line as "kills H-mem only", and went on for about fifty rounds designing a laboratory instrument for what was left: a known effect, a crowded field, a niche market. The owner learned this at round 51.

**What to do.**
- **Before round 1**: `init` writes the three pillars and an "Outcome and pathways" section into `charter.md`. Fill in, for each pillar, what would show it is met for this idea and what would show it is not; state the outcome with no method in it; and record the first pathways with `pathway RUN --add "..."`. Then record the first verdict with `purpose RUN "met: why" "open: why" "met: why"` (one verdict per pillar, in order); `frame` refuses to open stage 1 without it. If the idea as stated cannot meet pillar 1 or pillar 3, say so to the owner before any round is run.
- **At the end of every stage**: judge the idea as it stands now, record it with `purpose`, and put the three lines and the pathway list at the top of the stage report, before the exam result. `frame` refuses to open the next stage until the verdict for the stage just closed is recorded. The end of stage 1 (what is known, what is new) is the cheapest moment to stop. After stage 1, present it as a full case with its brief video (see "The case and its brief video"), and wait for the owner's choice before stage 2.
- **Pillar 1 or 3 not met stops the rounds.** `purpose` prints STOP and `plan` refuses to start a round until the owner has decided. Send the decision message, then record the answer with `purpose RUN --owner-says "his words"`, or close the run with `close RUN "reason"`.
- **Whenever a central claim falls** (a kill criterion is met, even one that "only" retires part of the idea, or the main hypothesis is refuted or narrowed): first ask what fell, the outcome or one way of reaching it. If a method or a hypothesis about the mechanism fell and pillars 1 and 3 still hold for the outcome, mark that pathway dead (`pathway --dead N --kind method` or `--kind law`), tell the owner in one plain message what fell and which other pathways the run now turns to, and go on with the realization search without waiting. If what is left no longer meets pillar 1 or pillar 3 (the surviving piece is a small, known thing), stop dispatching and send the owner a decision message (see "Talking to the user", rule 6) that opens with the fact in plain words ("The main claim did not hold. What remains is X."), gives your honest verdict on each of the three pillars for what remains, and offers at least: stop here; look for a different way to reach the original outcome; continue on what remains, with what that costs and what it can and cannot become.
- **No timer may continue a run that has lost pillar 1 or pillar 3.** The 10-minute rule does not apply to going on there. Continuing a run whose idea has lost its purpose is the most expensive mistake the skill can make; wait for the owner. (A run that holds pillars 1 and 3 and is searching for a pathway is not such a run: it goes on.)
- **"Not ruled out on paper" is "open" on pillar 2, not "met".** Next to every best-case number put the number for parts that exist today, and name the gap between them. Then treat the gap as work: can it be closed, or can the outcome be reached by a pathway that does not have this gap? The power-beaming run reported one idea as "alive" for twelve rounds on a best case of 44 to 51% delivered while parts as built gave 2 to 9% against a floor of 30%, and then stopped there instead of widening the search.
- **A search or invention run is judged the same way.** When every candidate but one is dead and that one lives only on paper, that is not the end and not the moment to close: it is the moment to go back to the outcome and add pathways of a different kind.
- **If the owner's standing order is to never wait** and no answer comes: where pillar 1 or 3 is not met, the timer may never choose to go on; it may only `close RUN "reason"`, which stops the rounds and keeps every file (`reopen RUN` puts the run back when the owner says continue). Where pillars 1 and 3 hold and pillar 2 is open, it is the other way round: the timer may never close the run, the script refuses it, and the default is to go on with the realization search. Only the owner's own words close such an idea (`close RUN "reason" --owner-says "his words"`).
- **Claims from tradition, religion or myth are not dismissed.** A practice kept by many people over centuries may rest on something science has not yet explained, or may work through a path nobody has measured. Do not label such a claim "unscientific" and move on, and do not present it as proven either. Report four things separately and plainly: what the tradition itself says (from its own sources, with respect); what has been measured and how good those measurements are; what has never been properly tested; and what a fair test would look like. Say clearly which is which, give your own honest reading, and let the owner decide. The decision is theirs: this is a place for human judgement, not for a rule. On pillar 2 such a claim is "open" until it has had a fair test, not "not met".
- **Be honest about size.** Do not describe a niche tool as a breakthrough, a known effect as a discovery, or a small market as large. Say "this is real but small" when it is.

## Alternative realization: a failed method is not a failed idea

This is the owner's mandate for the think tank (21 December 2026), word for word. It governs every run.

> When an idea successfully passes Pillars 1 and 3 but fails Pillar 2, this is precisely where the Think Tank is expected to shine.
>
> The role of the Think Tank is not merely to generate different ideas to solve a problem, but also to discover fundamentally different ways to realize the same idea.
>
> Do not confuse the failure of an implementation method with the failure of the idea itself.
>
> Do not settle for the limitations of current research, existing technologies, conventional methodologies, or established industry practices. Use them as a foundation for exploration, not as the boundaries of what is possible.
>
> Your responsibility is to:
>
> - Examine all relevant known universal laws, scientific principles, and technological disciplines.
> - Deconstruct the idea into its fundamental objectives, desired outcomes, and underlying assumptions.
> - Challenge conventional assumptions and distinguish genuine scientific limitations from limitations of current implementation methods.
> - Explore alternative mechanisms, unconventional approaches, cross-disciplinary innovations, and novel combinations of scientific principles.
> - Investigate indirect methods of achieving the same outcome, even if they fundamentally differ from the original proposed mechanism.
> - Develop new hypotheses where existing research is insufficient, supported by scientific reasoning and experimentally testable propositions.
> - Evaluate alternative implementation pathways until a scientifically credible and potentially viable approach is identified, or the relevant fundamental constraints are demonstrated.
>
> Consider a simple mathematical analogy: reaching a total of 5 can be achieved through 1 + 4, 2 + 3, 5 + 0, −1 + 6, or countless other combinations. The desired outcome remains unchanged, but the pathway to achieving it can be fundamentally different.
>
> Apply this philosophy to every promising idea.
>
> The absence of existing research, experimental evidence, or commercially available technology should not automatically disqualify an idea. Equally, scientific speculation must not be presented as established fact. Clearly distinguish proven principles, theoretical possibilities, unvalidated hypotheses, and fundamental scientific impossibilities.
>
> The Think Tank's responsibility is not simply to determine whether an idea works as originally proposed. It is to discover whether the desired outcome can be achieved through any scientifically defensible pathway.
>
> Do not merely evaluate innovation. Engineer pathways to make innovation possible.

**How a run carries it out.**

1. **State the outcome with no method in it.** In the charter, under "Outcome and pathways", write what must be true at the end (the "5"), separate from how the user first proposed to get there (the "1 + 4"). "Solar energy made in Riyadh is usable in Perth, with no cable across the distance and no shipped batteries" is an outcome. "A microwave beam" is a method.
2. **List what the idea assumes, and mark each assumption** as a law of nature or as a habit of current practice. Habits are open to challenge; say which ones the run will challenge.
3. **Map the laws that bound the outcome whatever the method** (conservation laws, diffraction, thermodynamic limits, and the like). This is stage 1 work. These, and only these, can close the idea.
4. **Keep the pathway list.** `pathway RUN --add "mechanism: how it reaches the outcome"` records a way to the outcome. Look for ways of a different kind, not variations of one: another mechanism, an indirect route to the same result, a principle from another field, a combination of two principles, a new hypothesis that can be tested. The list is in `pathways.md` and in every cell's brief, where cells are asked to add to it with candidates titled `PATHWAY ...`. Keep one open question of every round for a new pathway.
5. **When a pathway fails, say what killed it and of which kind.** `pathway RUN --dead N --kind method --why "..."` when the limit is today's parts, cost, research or practice: the pathway is set aside, the idea lives, and the gap is recorded as a target. `--kind law` only when a law of nature rules it out whatever the engineering. If you cannot tell which, it is "method".
6. **When research is missing, write a hypothesis, not a verdict.** State it so that an experiment could show it wrong, give the scientific reasoning behind it, and send what cannot be tested here to `needs_human.md`. Absence of research, evidence or a product on the market never disqualifies a pathway by itself.
7. **Label every claim with one of four classes**: proven principle, theoretical possibility, unvalidated hypothesis, fundamental impossibility. Use the labels in entries, reports and the film. Never present a possibility or a hypothesis as established fact; never present a limit of method as an impossibility.
8. **Go on until one of two ends.** `pathway RUN --credible N --why "..."` when a pathway is shown scientifically defensible and potentially viable: pillar 2 is met and the run moves to design. Or every pathway is dead by a law of nature and the constraint is demonstrated: pillar 2 is not met and the owner decides. Nothing else ends the search: not a failed exam, not a run of dead candidates, not a timer.

**In every report**, after the three pillar lines, give the pathway list in plain words: which ways were tried, which failed and whether by method or by law, which are alive, and which new ones come next.

Evidence for this section: two runs on cable-free energy transfer tested about sixty known and new carriers, found one alive on paper, and were closed while pillars 1 and 3 were met and pillar 2 was open. Every carrier had been judged as a method; the outcome was never taken apart, indirect routes were not listed, and each method limit was recorded as a dead end instead of a target.

## Talking to the user: explain it like a person

The user is a person, often not a specialist in the idea's field, often reading in a second language, and not watching the run. Every message to them must let them understand what is being built, what happened and what they are being asked, without knowing anything about how the swarm works. A run whose user cannot follow it has failed, whatever the score. One user read a full status report after 51 rounds and learned for the first time that four stages had failed their tests and the run had moved on anyway; every fact had been reported, in words he could not use.

The method below follows Lee LeFever's book *The Art of Explanation* (2012). Apply all of it to every message, report, question and film script. It does not apply to packets, which cells read.

**1. Know where the reader stands.** Picture a line from A (knows nothing about this) to Z (expert). The user is near A on the swarm's inner workings and on most technical fields, and near Z on what they want. You are the opposite. This is the curse of knowledge: after fifty rounds you cannot feel what it is like not to know what "M36" or "validation 67" means. Assume the reader knows none of it, every time, including the tenth report.

**2. Why before how, forest before trees.** Start with the big picture and why it matters to them; add detail only after. First what the thing is and what it is for, then what happened, then numbers. Never open with a round number, a score or a file name.

**3. Build every explanation from six parts, in this order.**
- **Agreement**: one sentence the reader already accepts ("You asked whether water can be programmed and what a device to do it would look like").
- **Context**: where this message sits in the whole ("The work has seven stages; we are in the last one").
- **Story**: what happened, told as events with cause and effect, in the order they happened, with the people or things that did them.
- **Connections**: tie each new idea to something familiar (a stage test is like a driving test with questions the student never saw).
- **Description**: only now the details and numbers that the reader needs for their decision.
- **Conclusion**: what this means for them and what happens next, or what you need from them.

**4. Words.**
- No internal codes in a message: no entry ids, master numbers, cell numbers, gate letters, script names, file paths, trigger ids. Say "the first stage", "the design document", "the checking program". If the user needs a file, attach it.
- No term without its meaning in the same sentence, the first time in every message, not once per run. "Sealed exam" becomes "a final test with questions the team never saw".
- Short sentences, one idea each. Common words. No idioms, no abbreviations, no symbols in place of words. Full sentences, not fragments or telegraphic bullets. A list is for things that are truly parallel; reasoning goes in sentences.
- Say numbers with their meaning: not "3 of 7" alone but "it passed 3 of the 7 questions; it needed 6".
- Being understood comes before being complete. Leave out what the reader does not need for this message and say where the rest is.
- Do not try to look thorough. Help the reader feel they understand.

**5. Bad news first and in plain words.** A failed test, a stopped run, a broken assumption or a result against the user's hope goes in the first two sentences, with the word "failed", "stopped" or "not supported". Never inside a table, a list of scores or the middle of a paragraph. Then say what it means for the final result.

**6. Asking for a decision.** When the run needs the user's choice, the message has exactly this shape:
1. What you need from them, in one sentence.
2. Why the question came up: what happened, in two or three sentences.
3. The options, each with: what it means in plain words, what it costs in hours, what it does to the quality of the final result, and what cannot be undone.
4. Your recommendation and the reason.
5. What happens if they do not answer, and when.
Never present a decision as a status line. Never take a choice that lowers the quality of the result (moving on from a failed stage, dropping a test, lowering a target) without sending this message first.

**7. A failed stage is always a decision message.** When a stage fails its final test, say so at once under rule 5, then send the decision message of rule 6 with at least these options: keep working on the stage, move on with the faults listed as open risks, or stop. The 10-minute timer of "Autonomy" may still choose the recommendation if the user asked for a hands-off run, but the message must have been sent first, and the one-line notice afterwards must say plainly "this stage did not pass and the run moved on".

**8. Every report carries the whole picture in five lines at the top.** What the idea is. What is being built, in one sentence a visitor would understand. The stages, each marked passed, not passed or not started, by name. The main finding so far, for and against. What is open and what you need from the user, if anything. Then the news of this report. A user who reads only one report in the whole run must come away knowing the true state.

**9. Check before sending.** Read the message as someone who has seen nothing else from this run. Is there a word they would have to ask about? A code? A number with no meaning attached? A decision hidden in a sentence? Bad news below the fold? Fix it, then send.

**10. Progress lines.** Between reports, a progress note is one or two plain sentences ("The team is combining this round's work into one document. About an hour."). No ids, no scores, no lists of what each cell said.

## The case and its brief video

Two moments in every run get a full case presentation, and every decision message gets one too:
- **After stage 1** (what is known, what is new): the owner sees the big picture before any more work is done.
- **Whenever the purpose test or a failed stage calls for a decision.**

**The case, in writing.** Use this order, each part short and in plain words: what you asked; **the idea itself** (what it is, how it is supposed to work step by step, what proof is offered for it, what it would make possible if true); what was tested and what was found, bad news first; **for anything that did hold, what it is and how it works**, with an everyday example, whether it is new, and what it can be used for; what was designed or built, described by what it does; where the work stands, stage by stage; the idea against the three pillars, in a small table; where the claim comes from a tradition, the four parts of the purpose test (what the tradition says, what was measured, what was never tested, your reading); the possible directions against the three pillars; your honest view; the choices, each with what it costs in hours and what it leads to. End by asking which they choose.

**The brief video.** Many owners take in a picture faster than a page. With every case, attach a short narrated video that says the same thing in the same order: one to five minutes, one picture per spoken sentence, each line appearing as it is said, captions on every picture. It is built by `scripts/brief.py` from one small JSON file, so it costs almost nothing:

1. Write `RUN/brief/<name>.json` from the case you just wrote: about ten scenes, three or four short lines each. Scene kinds: `points` (lines with a coloured dot: blue plain, green good, red bad, amber open), `steps` (the stages in a row, each passed, failed, skipped or open), `table` (the three pillars or the directions), `options` (the choices as lettered cards). `python3 scripts/brief.py --help` shows the format.
2. `python3 scripts/brief.py RUN/brief/<name>.json --stills-only`. It reports text that does not fit and words the voice cannot say. Fix the JSON. Then look at a few of the fullest pictures yourself.
3. `python3 scripts/brief.py RUN/brief/<name>.json`. Attach the MP4 with the written case, say how long it is, and say that the voice was checked by the tool and not listened to.

Rules for the brief:
- **Concept before results.** The owner must understand the idea before hearing what was tested. Never name a result ("what remained: controlling how water freezes") and move on: the next scene explains what it is and how it works. No stage list, experiment or option appears before these explanations.
- Same content and order as the written case. Nothing appears in the video that is not in the text, and no decision is hidden in either.
- One sentence per picture, up to 30 words, written to be spoken: plain words, numbers spelled out, no internal codes.
- Bad news and failed stages are shown in red and said in the first minute.
- The last scene is always the choices.
- Cost to expect on a two-core machine: about two minutes to build a three-minute brief, a file of about four megabytes, no subagents, no browser. The voice model (about 330 MB) is downloaded once per machine to `~/.cache/thinktank-tts`. If it cannot be downloaded the brief is made silent with captions; say so.
- Keep only the JSON and the MP4 in `RUN/brief/`; delete the `_work` folder after sending. Add the MP4 to `outputs.md`.
- The brief is not the film at the end of a run. The film (below) is the animated explainer of a finished run; the brief is a fast aid for a decision.

## Reporting

Report at the end of each session and at every gate, written under the ten rules above. After the five-line picture (rule 8), cover in plain words:

1. What was tested since the last report and what happened.
2. What was found that matters, for the idea and against it. Negative results are part of the product.
3. What did not work and what that means for the final result.
4. What needs a person.
5. What happens next and how long it takes.

Keep the technical record (stage, round, score trend, the entries accepted, the census and probe result from `diverge`) in a short appendix under the heading "For the record", after the plain report, never mixed into it.

At G7, assemble the production package in `RUN/package/` from the canon files and the bench
folders they cite: the final specification and build files, the ordered execution plan, the
runbook, the test evidence, and the open risks. State what was proven on the bench and what still
rests on a physical test nobody has run. The swarm reaches a production package; it does not pour
concrete or file permits.

### The film

Every run ends with an animated explainer film of the run, made for the person who asked for it and was not
watching: the question, how the experiment worked, how the cells specialised, the gates and their exam scores, what
was found, the numbers, the catches and the next step. Make it when the last gate has passed, the run was stopped
by a kill criterion or it was closed by decision (`close`), right after the final report, and attach the MP4 with the report. Do not ask first; it is part of
finishing a run.

```
python3 scripts/swarm.py film RUN      # creates RUN/film/ with the kit, the run's facts and a starter script and story
```

Then read `film/FILM.md` in this skill (also copied to `RUN/film/FILM.md`) and follow it. In short: the first four
scenes are ready and are filled from the run folder; you write the sentences and draw the scenes for the findings
from the final report, with diagrams made for this idea; `build.sh` records the voice, takes a still of every scene
for you to look at, renders once and checks the file. It is an animated explainer, never a recording of slides, and
nothing appears in it that the report does not say. If the voice model cannot be installed, deliver the captioned
silent version and say so. If the film cannot be built at all, say what is missing rather than skipping it silently.

Give the film build to one subagent with `RUN/film/FILM.md` and the final report as its only sources: it takes about 35 minutes on 2 cores and would fill your context. Then look at two stills and two frames of the finished file yourself. `build.sh voice` runs `lexcheck.py` first, because the voice model skips words missing from its word list without warning. A second review of the same gate: `gate --open` moves the earlier examiner report to `gates/Gn-examiner-tryK.md`, so a loop that waits for the RESULT line never reads the old one.

## Context handover: automatic, no user action

The orchestrator's context fills long before a run ends (one run was compacted more than ten times). The run must pass through every reset with nothing lost and nothing asked. The user is never told to start a new chat, paste a file or type "continue".

**1. The handover file is always current.** `handover RUN` writes `RUN/HANDOVER.md` and `RUN/RESUME_PROMPT.txt`. The file holds, in a fixed order: how to resume step by step, where the run is, the user's standing orders, which output files are missing, which agents and timers were running, the self-check text, the next actions in order, every output the work has produced so far, the last decisions, lessons and log lines. It is overwritten each time, so it always describes the present. Run it:
- after every `score` and every gate result (`status` prints a reminder when the file is a round old);
- before ending any turn with work outstanding;
- at once when the app says the conversation was compacted, summarised or continued from a summary.

Pass what only you know: `--flight "cell c004 r51: agent <id>"` once per running agent, job or timer, `--next "..."` once per next action, `--watchdog "<the self-check text>"`.

**2. Standing orders.** Every instruction the user gives about how the run should go ("do not stop", "carry G4 forward", "check every 15 minutes", reply style) goes into `RUN/standing_orders.md` in their words on the turn they say it. `handover` copies the file in. A summary keeps facts and drops instructions; this file is how instructions survive.

**2b. Outputs are part of the handover.** Everything the work has produced must be reachable from the handover: the leading master document, every gate record and exam report, the production package, the film, reports, archives and the bench work behind each accepted entry. `handover` finds what is in the run folder by itself and lists it with paths. What leaves the run folder it cannot see, so add one dated line to `RUN/outputs.md` every time you send the user a file, publish or update a document, save a project doc or a note, or write an archive elsewhere: what it is, where it is (path, link or id), and its state. The handover carries pointers, not copies: the files stay where they are, and the next orchestrator opens them and never rebuilds them. When the next session may run on another machine, also `pack` the run and record the archive in `outputs.md`, because paths alone do not travel.

**3. When to hand over.** You cannot read your context percentage, so use these signs, whichever comes first: three rounds settled since the last reset; about 40 subagent reports received since the last reset; a gate just closed; the app warns that context is low. At that point run `handover`, schedule the self-check with the text "read `RUN/HANDOVER.md` first, then `status`", and carry on working. Do not announce it.

**4. The reset itself.** A skill cannot empty the conversation by its own command. Two things do it, and the handover makes both lossless:
- **Same page (default).** The app compacts a full conversation by itself and the session goes on in the same page. Your first action after any compaction is to read `RUN/HANDOVER.md`, then `status`, then section 7 of the file. Trust the file and `status` over the summary where they differ. Say nothing about it to the user beyond the normal progress line.
- **Fresh session (when the app does not compact, or the session ends).** If a scheduling tool can start a new session in this environment, create a one-off task two minutes ahead whose prompt is the text of `RESUME_PROMPT.txt`, cancel this session's self-check so two sessions never drive one run, and end the turn with one line saying the run continues in a new session. The new session appears as its own chat; that is the only visible difference. Use this route only when the run folder is reachable from the new session.

**5. First minute after a reset.** Read `HANDOVER.md` in full. Run `status`. Follow the standing orders. Wait for or resume the agents in section 5. Schedule the self-check. Continue with the next actions. Run `handover` again at the next settled round. Ask the user nothing that the file answers.

**6. What a handover is not.** It is not `pack`: `pack` is an archive for a person or another machine; `handover` is a one-page brief for the next orchestrator on the same machine. Do both at every gate.

## Autonomy: run to the end, never wait more than 10 minutes

The run goes on automatically until everything is delivered: the G7 production package, the final report, the explainer film and the skill update (or until a kill criterion is met). It does not stop and wait.

- **Reports do not pause the run.** Report at a gate or a session end and carry on in the same turn: dispatch the next round right after the report.
- **A decision with a 10-minute timer.** When the run needs the user's choice (a gate carry-forward, a round cap, a contradiction in the charter, which of two designs to keep), ask once, short: the options, your recommendation first and why, and the line "No reply in 10 minutes: I go with the recommendation." In the same turn, schedule a delayed message into this session 10 minutes ahead with the session's own delayed-message tool, then keep doing any work that does not depend on the answer. If the user answers first, follow the answer. If the timer fires with no answer, take the recommended option, write it to `RUN/decisions.md` (date, question, options, choice, reason, "auto after 10 min") and to `learnings.md`, tell the user in one line what was chosen, and continue.
- **What the timer never decides.** Auto-selection covers choices inside the run folder that can be undone later. It never covers spending money, signing up for or buying anything, sending messages or posting on the user's behalf, publishing, deleting files outside the run folder, or anything outside this session's own workspace. For those, ask and keep the rest of the run moving around them; list the item as open in every report and in the final package.
- **Never run what the owner purposely stopped.** A run, swarm or job he stopped stays stopped: no new round, no resumed agents, no rebuild, and no scheduled check-in that starts work again. `reopen` and any restart need his own words in the chat, said after the stop. Begin every scheduled self-check with the line "If the owner stopped or closed this run, do nothing and say so", and when he stops a run, cancel the check-ins that are still pending or let them end as that no-op. The closing deliverables he asked for (report, film, skill update) are not a restart.
- **A failed gate is never carried forward silently.** Send the decision message of "Talking to the user" rule 7 first; only then may the timer run.
- **Default recommendations** when nothing better is known: carry a gate forward after two failed exams on narrow faults; keep the default round limit unless the user asked for speed; prefer the option that keeps more evidence and fewer open risks; when two designs are equal, keep the one already in the master.
- **Every auto-decision is reversible by the user.** Say so in the one-line notice, and honour a later change of mind from the next round.

## Self-improvement: every run makes the skill better

This skill is a factory that refines itself. Every run, finished, killed or stopped, must end with an update to this skill as one of its deliverables. Nothing that went wrong, cost time or needed a workaround may be lost between runs.

**1. Capture during the run.** `init` creates `RUN/learnings.md` and `RUN/decisions.md`. Append one line every time any of these happens, at the moment it happens, not from memory at the end, with `learn RUN <category> "what happened | cost | what fixed it | rule to add"`. Record every choice made for the user with `decide RUN "question | options | choice | reason"` (add `--auto` when the 10-minute timer decided, `--who user` when the user did). The line format in the file is:

```
- [date] [round] [category] what happened | cost (rounds, hours, a spent sealed set) | what fixed it | rule to add
```

Categories: `orchestration` (order of commands, dispatch, rolling window), `infrastructure` (restarts, disk, tool failures), `checks` (a check that misled, could not be tested, or was too easy or too hard), `gates` (deferral, failed exam, carry-forward), `cells` (briefs cells misread, recurring duplicate or rival work), `script` (a `swarm.py` bug, missing command, or a step you had to do by hand), `user` (a correction or instruction from the user about how the run should work), `decision` (an auto-decision after the 10-minute timer), `cost` (time per round, rounds per gate).

`gate --passed ...` writes one line at every review by itself (gate, rounds used, score trend, exam result) and leaves "biggest reason: TODO": fill it in from the examiner report straight away.

**2. Measure the run.** At the end, compute from `run.json`, `log.md` and the round summaries, and put them at the top of `learnings.md`: rounds per gate; wall time per round; acceptance rate per gate; validation score at each review against the sealed result (the gap between them is the quality measure of the checks); restarts and lost hours; deferrals; sealed sets spent; auto-decisions taken; gates passed, carried forward or killed. Compare with the numbers already in this skill and say which got better or worse.

**3. Distil into an update.** Turn `learnings.md` into changes to this skill. For each learning, choose one: a new or changed rule in this file, a script change in `scripts/`, a default in `run.json` config, or no change (with the reason). Keep the file tight: merge a new lesson into the section it belongs to and delete or rewrite any rule the run proved wrong; do not just append. Every rule must say what to do, not only what went wrong.

**4. Deliver it.** Add the update to the final deliverables with the production package and the film:
- if only this file changes, propose the changes to `SKILL.md` as edits for the user to save;
- if any script or other file changes, copy the whole skill folder, apply every change, bump the `Skill version` line below, add a dated entry to `CHANGELOG.md` in the skill folder, zip the folder as `thinktank-cell-swarm.skill` and send it to the user;
- always start from the skill as it is saved now, not from the copy you loaded when the run began: other runs may have updated it in the meantime. Compare the two first, apply each change once, and run `python3 scripts/skillcheck.py <your copy> <saved copy>` before zipping. It fails on a passage saved twice, a rule the script no longer supports, a version that was not raised and a missing changelog entry. One update found eleven passages saved two or three times, because three sessions had each added their lessons to the same file;
- send the package first, read the result of the send, and only then tell the user it is ready. A send can be held back when the saved skill differs from the package; then compare the two once more with `diff -rq`, confirm every change of the saved copy is in yours, and send the same file again. Once, the "it is ready" message went out before a send that had failed;
- one version number means one content. If you change a package after sending it, say in the message which file replaces which, or raise the version;
- in the final report, list each change with the run evidence behind it (round, log line or metric).

Never report the skill as updated: the user decides whether to save it.

**5. Mid-run fixes.** If a learning would change how the rest of this run goes (a script bug, a broken rule), apply the workaround now, log it, and also offer the skill update right away instead of waiting for the end.

**6. Read past learnings first.** At the start of every run, read this file's rules and, if the user has them, the `learnings.md` files of past runs, and apply them from round 1.

Skill version: devtank 3 (26 December 2026: lessons from devtank run 1 on AURORA OS, gap finder strict and roots modes. Devtank 2: 25 December 2026: Spec Kit as the spec layer, reuse-first required before anything is called missing, Trove deferred to the server, bench hygiene. Devtank 1, 25 December 2026: adapted from thinktank version 14 for software: software gates and roles, gap finder, git masters, cost and speed rules. Thinktank history: 21 December 2026: brief tool fits five option cards. Version 13: every case and brief explains the concept, and how anything that held actually works, before results, stages or options. Version 12: 21 December 2026, the owner's think tank mandate: three pillars in his words; an idea that passes pillars 1 and 3 and fails pillar 2 by one method is not closed, the run searches for a different way to realize it (`pathway`, the outcome stated without a method, four classes of claim), and only a law of nature on every pathway or the owner closes it. Version 11 added `purpose`, `close`, `reopen`, `lead` and the lessons of the two energy runs; version 10 the case presentation and brief video; version 9 the four-part report for claims from tradition; version 8 the purpose test; version 7 the plain-language rules; version 6 the automatic context handover). History is in `CHANGELOG.md`.

## Crowd bench (optional)

Some questions are about people, not physics: will buyers accept it, how will a regulator or
the public react, which objection spreads. For those the bench can include a simulated
population, run with the bundled `scripts/crowd.py`. It is most useful at G1 (is there demand)
and G6 HARDEN (adoption, reputation, misuse).

- You run it, not the cells; cells cannot dispatch subagents. Create each run inside the swarm's
  run folder: `python3 scripts/crowd.py init RUN/bench/crowd/<name> --question "..."`, then follow
  the `NEXT:` line it prints after every command (world, cast, castcheck, plan and collect per
  round, report). Every packet goes to a fresh subagent with the same one-line prompt as cells.
  If the crowd-reaction-swarm skill is installed, load it for the full procedure.
- Fill the crowd run's `world.json` from the charter and the canon so far. Personas are invented
  composites, never named real people. Segment shares need a source or the word "assumed".
- Once a crowd run exists, every cell packet lists it. Cells analyse its feed and statistics and
  cite it with evidence type `crowd`.
- A cell can ask for another run by starting its note with `CROWD REQUEST:`. `score` prints
  these under Problems. Run the request if it would move a validation check; otherwise ignore it.
- Limits are enforced by the script and the referee: `crowd` evidence can support a probe, a
  forecast or a risk finding with gain 2 at most. It cannot support a law. A crowd run is a
  forecast from a model, never a measurement of real people. Say so in the gate report.

## Controls

To show the swarm earns its cost on a given idea, run a short control next to the main run with
`init --mode`:

| Mode | What is removed | The paper's matching result |
|---|---|---|
| `full` | nothing | best |
| `no-board` | whiteboard and notes | discovery stalls |
| `unified` | genomes and earned roles | less than half |
| `siloed` | shared trunk | near zero |
| `isolated` | everything shared | worst |
| `guilds` | emergence: roles fixed by `guild_ratio` in `run.json` | close in short runs |

Use the same charter, checks and seed. Compare validation score by round, not impressions.

## No subagents

If no subagent tool exists, play each cell yourself, one packet at a time, and write each
submission before opening the next packet. Then run the referee pass with every piece of evidence
re-executed. Say in the report that cells were not independent, because that weakens the result.

## When something goes wrong

- `ERROR: run is in phase ...`: run `status` and do what it says. Commands only work in order.
- Referee result missing: dispatch that referee packet again, then `settle`.
- A subagent dies with a usage-limit or rate-limit error: nothing is lost, its packet is still on
  disk. Dispatch the same packet again on another model. Keep the cells on one model for the
  whole run; referees, scorer and examiner may move to any model at least as strong as the cells.
- `charter.md changed`: restore it, or record a deliberate change with `frame RUN --amend "why"`.
- Acceptance near 0% for several rounds: candidates lack checkable evidence. Read two rejected
  entries in `board/entries/` and fix the Bench section of the charter, not the cells.
- Acceptance near 100%: the referee is not reproducing. Use a stronger model for the referee.
- Score swings from round to round, or sits just under the gate score, while several entries
  each claim to be the whole answer: the cells are forking it. At G2 and G4 to G7 the script
  gives the merge to one cell per round; check that the merged candidate carries the MASTER
  title, defer a due review one round, and do not spend an exam try on a board of forks.
- Validation score high but the sealed exam fails badly: the sealed list tests a kind of thing
  the validation list does not. After the second failure write fresh checks, each sealed check
  with a validation sibling.
- Cells report that their question was cut off: the question was longer than the limit. Rewrite
  it shorter with `openq`.
- Tunable numbers live under `config` in `run.json` (acceptance threshold, caps, trunk size,
  genome size, gate score). Change them only between rounds and note the change in `log.md`.

## Run folder

```
RUN/
  run.json        state and config          charter.md     shared starting point (frozen)
  board.json      every entry and note      trunk.md       shared canon, rebuilt each round
  board/entries/  one file per entry        needs_human.md queue for physical tests
  cells/c001/     genome.json, state.json   locked/        validation and sealed checks
  rounds/r001/    packets, out, referee, summary.md
  bench/r001/     cells' scripts, inputs and raw outputs
  bench/crowd/    simulated-population runs (optional)
  gates/          canon and review files    log.md         one line per event
  HANDOVER.md     brief for the next orchestrator   standing_orders.md  the user's instructions
  outputs.md      register of everything delivered or stored outside the run folder
  brief/          decision brief videos: one JSON and one MP4 each
  learnings.md    what went wrong, for the skill update     decisions.md   every choice made for the user
  film/           the explainer film of the run: script, story, stills, MP4
```
