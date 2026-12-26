## devtank 3, 26 December 2026

- Lessons from devtank run 1 (G1 to G3): sealed checks need visible siblings; only the merge cell submits a MASTER; one open question per cell; set the lead before the scorer; check the master before every exam; owner-locked constitution; gap finder at gates with --roots, --reuse, --strict; product decisions behind a setting; long timeouts for mutation checks.
- `gapfind.py`: `--roots` (paths relative to shared clones, :line ignored) and `--strict` (every cited path must resolve).
- `reusecheck.py`: shallow clones of top results instead of API blueprints, rate-limit retry.

## devtank 2, 25 December 2026

- Spec Kit (MIT) vendored as the spec layer: constitution, a spec, plan, and tasks per feature from G2, converge every round, checklists as lab checks, analyze for inspectors, bug process at G6.
- reuse-first (MIT) vendored: `scripts/reusecheck.py` searches once per gap and caches; `gapfind.py --reuse` marks unsearched gaps; nothing is missing until searched.
- Trove deferred to the real server.
- Bench hygiene: no toolchain commands inside shared clones.
- `vendor/NOTICE.md` lists third-party licences.

## devtank 1, 25 December 2026

- Forked from thinktank-cell-swarm version 14 for building software.
- Gates: inventory, contracts, slice, design, build, harden, release. G1 also merges into one gap matrix.
- Roles: builder, inspector, architect, verifier.
- Defaults for cost and speed: one candidate per cell, 12 rounds per gate, referee batch 12, 300 s bench runs, gate review from round 2.
- New gap finder script and cost and speed rules.

# Thinktank Cell Swarm: change log

Newest first. Each entry names the run that produced the lesson and the evidence behind it.

## Version 14 - 21 December 2026 - Water Programming, five option cards

Evidence: a fifth choice was added to the Water Programming brief and the second line of each option card touched the card's lower edge; the tool reported no problem.

- **`scripts/brief.py`**: with five option cards the type is smaller and the second line sits inside the card; six or more cards are reported as a problem.

## Version 13 - 21 December 2026 - Water Programming, concept before results

Evidence: the owner on the first brief video (21 December, 10:39 Riyadh): the second scene listed what did not work, then what works, then went straight to the experiments "without clearly describing what it works and how it works. I need to understand the concept before you start experimentation." The brief was rebuilt with four explaining scenes first (13 scenes, 49 pictures, 305 seconds, 5.9 MB). Started from version 12 as saved; two packages sent earlier the same day from this run under the numbers 11 and 12 are replaced by this entry and must not be saved.

- **Case order** (SKILL.md, "The case and its brief video"): after "what you asked" comes the idea itself (what it is, how it is supposed to work, the proof offered, what it would make possible); every result that held is followed by what it is and how it works; what was designed is described by what it does. Stages, experiments and options come only after.
- **Brief rule**: concept before results. The brief may run up to five minutes (was four) when the concept needs it.
- **Known, not fixed**: `brief.py` does not check that an explaining scene comes before the first stage or option scene; it is a rule for the writer.

## Version 12 - 21 December 2026 - the owner's think tank mandate (scientific innovation and alternative realization)

Evidence: the owner's text of 21 December, 23:07 Riyadh, "Think Tank - Scientific Innovation and Alternative Realization", given after two runs on cable-free energy transfer were closed while the idea met pillars 1 and 3 and only pillar 2 was open. Run record: `beam-swarm/decisions.md` (closed by timer on a wrong reading of the third rule), `beam-swarm/purpose.md`, the final report of both runs.

- **Three pillars, in the owner's words** (SKILL.md, `swarm.py`): Transformative Impact; Scientific and Technological Feasibility; Commercial Value and Market Opportunity. They replace the wording of version 11 in the text, the charter template and every script message.
- **New section "Alternative realization: a failed method is not a failed idea"** (SKILL.md): the mandate word for word, and eight steps that carry it out in a run (state the outcome with no method in it; mark assumptions as law or habit; map the laws that bound the outcome; keep the pathway list; say whether a pathway died by method or by law; write hypotheses where research is missing; label every claim with one of four classes; go on until a pathway is credible or every pathway is dead by a law of nature).
- **What each verdict leads to** (SKILL.md, `swarm.py`): pillars 1 and 3 met with pillar 2 open is no longer a reason to stop or to ask; `purpose` prints REALIZATION SEARCH and the run goes on. Pillar 1 or 3 not met still stops the rounds. Pillar 2 may be recorded "not met" only when every recorded pathway is dead by a law of nature; the script refuses it otherwise. Before: version 11 stopped on any "not met" and let a timer close a run with pillar 2 open.
- **`pathway RUN --add / --dead N --kind method|law --why / --credible N --why`** (`swarm.py`, new): the list of ways to reach the outcome, kept in `pathways.md`, shown in `status` and written into the trunk, so every cell sees which ways are dead and why, and is asked for new ones as candidates titled `PATHWAY ...` with each claim labelled proven principle, theoretical possibility, unvalidated hypothesis or fundamental impossibility.
- **`close` and `gate --killed` are guarded** (`swarm.py`): while an idea holds pillars 1 and 3, neither a timer nor a kill criterion met by one method can end it. Only the owner's own words (`--owner-says`) or every pathway dead by a law of nature can.
- **Charter** (`swarm.py`): `init` adds an "Outcome and pathways" section; kill criteria are to be written about the outcome, not about one method.
- **Central claim falls** (SKILL.md): first ask whether the outcome or one way of reaching it fell; a fallen method turns the run to other pathways without waiting.
- **Reports and film** (SKILL.md, `film/FILM.md`): the pathway list follows the three pillar lines.
- **`skillcheck.py`**: two more stale phrases.
- **Known, not fixed**: the four classes of claim are asked for in the trunk and the text but are not a checked field of a submission; the referee is not yet told to reject a limit of method presented as an impossibility; runs made before version 12 have no "Outcome and pathways" section in their charter and need it added with `frame --amend` when they are reopened.

## Version 11 - 21 December 2026 - the two cable-free energy runs (first run stopped at gate 3 after 26 rounds; second run closed at gate 3 after 16 rounds)

Evidence is in `energy-swarm/learnings.md`, `beam-swarm/learnings.md`, `beam-swarm/decisions.md`, `beam-swarm/gates/G2-examiner-try1.md` and the final report of both runs. Started from version 10 as saved. `swarm.py` had not changed since version 8, so this session's script changes were merged onto it three ways with no conflict; the text changes were applied to the version 10 text one by one. Two earlier packages of this update were sent on the same day under the number 9, before versions 9 and 10 of another run were saved; this entry replaces both.

- **The purpose test carries the owner's three rules word for word** (SKILL.md, `swarm.py`). Evidence: the owner's message of 21 December, 09:02 Riyadh, restating the rules. Changed against versions 8 to 10: rule 2 is now scientific soundness alone (established foundations plus innovation, differentiation and technological advancement); commercial value moved from rule 2 into rule 3, joined with the market opportunity (scale across industries, new revenue streams, long-term growth). Each rule gets a verdict of met, not met or open, with a short guide on how to read each rule.
- **How to read each rule** (SKILL.md). Evidence: the owner's message of 21 December, 09:07 Riyadh, after the energy run was scored "not met" on rule 3 because nothing could be sold today: "the point is not whether I can enter it or not, the point is whether it exists or not and has potential". Rule 1 is judged on potential if the idea worked; rule 2 is the test of the idea itself; rule 3 is judged on the market that exists and its size and growth, with a source; no verdict may rest on what the owner can or cannot do. A run had been closed on the wrong reading and was handed back to the owner for the decision.
- **The script enforces the test** (`swarm.py`): `init` writes the three rules into the charter with "met if" and "not met if" lines to fill; `purpose RUN "..." "..." "..."` records the verdict in `purpose.md`; `frame` refuses to open stage 1 without a first verdict and refuses each later stage until the stage just closed has one; a "not met" makes `plan` refuse a new round until the owner's answer is recorded (`purpose --owner-says`) or the run is closed; `status` shows the latest verdict. Before: the test was a rule in the text only, and two runs went on past the point where it failed.
- **Claims from tradition** (SKILL.md): the four-part report of version 9 is kept; added that such a claim is "open" on rule 2 until it has had a fair test.
- **Never run what the owner purposely stopped** (SKILL.md, autonomy). Evidence: the owner's instruction of 21 December. No restart, resume or scheduled check-in may start work on a stopped run; `reopen` needs his own words; self-checks start with a do-nothing line for stopped runs.
- **Delivering the update** (SKILL.md, self-improvement): send the package, read the result, then announce it; a held-back send is compared with the saved copy and sent again; one version number means one content. Evidence: on 21 December the "ready" message went out before a send that had been held back, and two different files were both sent as version 9 while another session saved its own versions 9 and 10.
- **`close RUN "reason"` and `reopen RUN`** (`swarm.py`): a run closed by decision is not a kill. `close` stops the rounds, records the reason and keeps every file; `reopen` puts the run back in the phase it was in. Before: the second run was closed by hand, `status` still said "plan the next round", and the film kit could only say "still open" or "stop condition met".
- **Purpose test, further rules** (SKILL.md): a best case on paper is "open" on rule 2, not "met", so the number for parts that exist today goes next to it and the gap is named; search and invention runs are judged the same way; no timer may continue a run, and where the standing order is never to wait the timer may only `close`. Evidence: one idea was reported as "alive" for twelve rounds on a best case of 44 to 51% while built parts gave 2 to 9% against a floor of 30%, without the owner being shown that everything turned on rule 2.
- **`lead RUN ID`** (`swarm.py`): names the leading master when two are accepted in one round. The merge brief, the trunk, the scorer packet, the examiner packet and the handover follow it; the referee is asked to mark one with "LEAD". Before: the tie-break led with the master that lacked the main repair in rounds 12, 13 and 14.
- **`gate --carry RISK...`** (`swarm.py`): carries a failed gate forward by owner decision in one command. Before: a hand-written script against the `Run` object.
- **The proof gate ends in one artifact** (`swarm.py`, SKILL.md): G3 is a merge gate; its master is `model.py` with `ledger.md`, each row marked as used for repair or held out. Before: the first round of G3 scored 25 with no merged proof file.
- **Merge brief lists the master's own round** (`swarm.py`): entries of the same round as the leading master were written in parallel with it and are not in it, even with lower ids; they are now listed (up to 24), and separate layers must be built into the master. Before: two merge cells skipped the any-distance layers and the exam's main fault stayed in two masters.
- **`gate --defer` carries its reason into the next merge brief** (`swarm.py`).
- **`openq` refuses a question over 900 characters** (`swarm.py`): it used to cut it, which removed the order "submit it as MASTER" from a planned round.
- **Gates** (SKILL.md): three questions off the model's own rows before a model exam (first exam failed 7 of 11 on a model that was a table); a repair skipped twice becomes open question 1 as one job for several cells; a merge gate's first score is not a signal; name a master from its entry file.
- **Checks** (SKILL.md): every sealed check carries a fallback case.
- **Phase 0** (SKILL.md): rules for a second run on the same idea, and for search and invention runs (one invention question per round, a named source for every number, the list of dead candidates is part of the product, say plainly whether anything new was found).
- **Dispatch** (SKILL.md): at most five background starts per message; a refused start waits, it is not run in the foreground; a plain line to the user before any blocking batch. An account usage limit is told to the user at once with its reset time, and retried once after it.
- **After a gate passes** (`swarm.py`): the NEXT line says that an edited charter needs `frame --amend`.
- **Film kit** (`film/engine.js`, `film/FILM.md`, `swarm.py film`): outcome `closed` with its own line and starter sentence; a section on one film for two runs; marks on cards must be HTML; keep large numbers clear of crossing lines.
- **`skillcheck.py`**: three more stale phrases.
- **Known, not fixed**: `film` reads one run folder, so a two-run film needs `facts.json` edited by hand; the genome probe fell from 6 of 12 to 2 of 12 cells between rounds 15 and 16 and the cause was not looked into; the three questions before a model exam are a rule for the orchestrator, not a script check.

## Version 10 - 21 December 2026 - Water Programming, decision brief

Evidence: the owner's message of 21 December: the case presentation he had just received is how a case should be presented after the first run; he is a visual person and wants a video summary that is informative, fast and cheap, without loading context, processing or storage.

- **`scripts/brief.py`** (new): builds a narrated decision brief video from one small JSON file. One picture per spoken sentence drawn with Pillow, offline Kokoro voice, joined by ffmpeg; no subagents, no browser. First use: 36 pictures, 203 seconds, 3.8 MB, built in under two minutes on two cores. It checks text fit, completes the voice word list for plurals and other word forms, and reports any word the voice would skip (the first build silently dropped ten words, among them "Zamzam", "molecules" and "videos").
- **New section "The case and its brief video"** (SKILL.md): the fixed order of a case; a case with its brief after stage 1 and at every decision; rules and cost for the brief.
- **Purpose test**: after stage 1 the run waits for the owner's choice before stage 2.

## Version 9 - 21 December 2026 - Water Programming, second look

Evidence: the owner's instruction of 21 December: study the place of the idea in Islam (Zamzam water and recitation), "don't dismiss this as non-scientific", "inform me clearly and let me decide", "sometimes the route of myth in history goes back to scientific foundations that humans have not yet uncovered".

- **Purpose test**: claims from tradition, religion or myth are not dismissed and not presented as proven. They are reported in four separate parts (what the tradition says, what has been measured and how well, what has never been tested, what a fair test would be) and the owner decides.

## Version 8 - 21 December 2026 - Water Programming run, stopped at gate 7

Evidence: the owner's message of 21 December stating the three conditions behind the think tank (enormous potential impact; scientifically sound and commercially valuable; significant market) and that the Water Programming run had gone on after its result negated all three. Run record: the kill criterion for the memory hypothesis was met at gate 2 and at every later gate; rounds 15 to 52 were spent on what remained.

- **New section "The purpose test"** (SKILL.md): the three conditions in the owner's words; written into the charter before round 1; judged at the end of stage 1; a full stop and a decision message whenever a central claim falls; no 10-minute timer on that decision; one line per condition in every later report; honesty about size.
- **Gates**: "partly killed" is named and routed to the purpose test.

## Version 7 - 21 December 2026 - Water Programming run, during gate 7

Evidence: the user's message of 21 December after reading the first full status report of the run: reports were "a long list of long jargon", failed stages had moved forward without the options being explained, and he could not tell what was being designed and built. He asked that the method of Lee LeFever's *The Art of Explanation* be applied in full, in this skill only.

- **New section "Talking to the user: explain it like a person"** (SKILL.md): ten rules. Where the reader stands (A to Z scale, curse of knowledge); why before how; six parts in order (agreement, context, story, connections, description, conclusion); word rules (no internal codes, every term explained in the same sentence, short full sentences, numbers with their meaning); bad news first; the fixed shape of a decision message; a failed stage is always a decision message; a five-line whole picture at the top of every report; a check before sending; plain progress lines.
- **"Reporting" rewritten** to sit under those rules, with the technical record moved to an appendix.
- **Autonomy**: a failed gate is never carried forward silently; the decision message goes out before the 10-minute timer may run. Before: gates 5 and 6 of this run were carried forward under a stopping rule stated once inside a status report.

## Version 6 - 21 December 2026 - Water Programming run, during gate 7

Evidence: that run's `learnings.md` and the user's instruction of 21 December ("create a full handover package ... triggered automatically ... load the handover package and resume the work automatically").

- **`handover` command** (`swarm.py`): writes `HANDOVER.md` (how to resume, state, standing orders, missing output files, agents in flight, self-check text, next actions, last decisions, lessons and log lines) and `RESUME_PROMPT.txt`. Before: the run's orchestrator context was compacted more than ten times; each time the state came back from the app's summary, which kept facts but lost agent ids and some instructions, and the self-check text had to carry the state by hand.
- **`standing_orders.md`**: the user's instructions for the run, in their words, copied into every handover.
- **`status` reminds** when the handover is a round old.
- **Outputs in the handover** (`swarm.py`, SKILL.md): `handover` lists every output found in the run folder (leading master, gate files, package, film, archives, bench work) and copies in `outputs.md`, the register of what was sent to the user or stored elsewhere. Added the same day at the user's request: "include everything ... any outputs that were generated by the work".
- **New section "Context handover"** in SKILL.md: when to hand over (three settled rounds, about 40 subagent reports, a closed gate, a low-context warning), the two reset routes (the app's own compaction in the same page; a scheduled fresh session), the first minute after a reset. The old rule "stop at a settled round, pack, report, continue in a fresh session" is removed: the run no longer stops for context.
- **Stated limit**: a skill cannot empty the conversation by its own command; it can only make the app's reset lossless or start a fresh session through a scheduling tool.

## Version 5 - 19 December 2026 - Resonance impact run (closed at gate 1 by its stop rule after 9 rounds and three exams)

Evidence is in the impact run's `learnings.md`, `decisions.md` and `gates/G1-review-1.md` to `G1-review-3.md`.

- **A fresh sealed set keeps its count and hardness** (`SKILL.md`, Gates): the first set failed twice on the same three facts about the lead; adding easier checks to the fresh set would have passed the gate at 75%. The fresh set kept ten checks and the run was closed by its stop rule.
- **Change the lead when the failing checks are facts, not gaps** (`SKILL.md`, Gates): safety limits were a gap and closed in one round; impact size, a single published measurement and a cheaper incumbent were facts and did not close in three rounds.
- **Four round-1 demands for search claims** (`SKILL.md`, checks): measured effect on the real target, device safety limits, cost per unit of benefit against every incumbent, ranked shortlist. Each was found missing only at an exam.
- **Blocked hosts go in the charter's Bench section** (`SKILL.md`, Phase 0): two problem sizes rested on secondary pages because primary sites could not be reached.
- **Film kit** (`film/engine.js`, `film/film.html`): the three ready scenes take an optional heading and timing so a run's own chapter numbers fit; the two-part announcement line may be left out; the gate cards' small text and the sub-line style were 20 and 22 px and are now 26 px, the kit's own floor.
- **Film kit, gates scene** (`film/engine.js`): a gate reviewed more than twice now shows every try (the middle try was lost before), with a note for gates not reached.
- **`lexcheck.py` warns on letter names written as one word**: "US" passed because "us" is a word, and the voice said "us dollars". A warning, not a stop, because "AI" is said correctly.
- **Film title is cut at a word** (`swarm.py film`): it was cut mid-phrase at 40 characters and set the file name. Set a short title in `facts.json` all the same.
- **Known, not fixed**: `narrate.py` can put a sentence break after a short opening clause ("If not,"); the starter line "One gate failed on the first try" is wrong for a gate with three tries (write `gates.t12`, `gates.t3` lines instead); `build.sh setup` does not pin the voice library when one is installed; `peek.py` waits 60 s before reporting a page error.
- **`pack --light` leaves out the film installs** (`swarm.py`): the light archive of the impact run was 633 MB, almost all of it the film kit's `node_modules` and voice model; it now skips them and the render work folders.
- **`seal` names the right next step** (`swarm.py`): after a spent set it printed `frame`, which then refused; it now prints the phase the run is in.

## Version 4 - 19 December 2026 - Resonance runs (business run closed at gate 1 by its stop rule; project-ideas run at gate 2)

Evidence is in the business run's `learnings.md`, `gates/G1-review-1.md` to `G1-review-3.md` and its film folder.

- **The voice step checks every narration word** (`film/lexcheck.py`, `film/lexicon-extra.txt`, `film/build.sh`): missing plurals, possessives, -ed, -ing and joined words are built from words the voice model has; a word that cannot be built stops the build. Before: 12 words were skipped silently in the Resonance film until added by hand.
- **Film kit** (`film/engine.js`, `film/film.html`, `film/FILM.md`): SVG items scale about the centre of their own box (they ended about 18 px off); no text under 26 px; role and count columns adapt when a role or a count is absent.
- **`gate --open` keeps an earlier examiner report** as `Gn-examiner-tryK.md` (`swarm.py`). Gate 1 was reviewed three times; the old report had to be renamed by hand before each wait loop.
- **Check rules for money, size and market claims**: central values or ceilings stated in the charter; single-vendor shares; each market counted once; customer payback. A family value fell from 1.04 bn to 0.45 bn between rounds 7 and 9 as inputs were sourced, and the stop rule turned on the central-or-ceiling reading.
- **Amending a claim**: re-read the old one. An amendment dropped the company-value route for two rounds.
- **Orchestrator context**: background dispatch and file waits; the film build goes to one subagent.

## Version 3 - 19 December 2026 - cable-free energy run, after round 16

Evidence is in that run's `learnings.md` and `gates/G2-review-1.md`, `G2-review-2.md`.

- **Gate 2 has one merging cell per round** (`swarm.py`: G2 added to `MASTER_GATES`; merge brief and patch brief for G2). Before: seven cells each submitted a whole "model version 3" in round 14; validation sat at 79 for rounds 12 to 14. After: 86 in round 15, 88 in round 16, one model.
- **Merge lag is planned for**: the master trails the fixes by one round by construction; run one merge round before each exam. The merging cell takes 30 to 37 minutes; start it first and wait for it.
- **Yardstick section in the charter template** (`swarm.py`): one benchmark and basis fixed before round 1; the benchmark may not be a candidate; demonstrated and calculated values are labelled. In the energy run the "2 times the benchmark" bar ranged eleven-fold between scripts until the charter fixed it.
- **The charter can be wrong**: an accepted entry that contradicts a charter rule is acted on in that round. A yardstick rule double-counted cable converter stations from round 6; cells proved it in round 7; the exam failed on it in round 15.
- **Sealed checks are written on the swarm's own stated basis**, and a fresh list is sealed whenever `frame --amend` changes the yardstick or the central case. One exam try was lost to a check tied to earlier-gate values.
- **Every sealed check has a validation sibling** (two runs: 92 against 2 of 7, 93 against 4 of 8).
- **`learn` and `decide` commands; `learnings.md` and `decisions.md` created by `init`; every gate review writes its own learnings line** (`swarm.py`).
- **`scripts/skillcheck.py`** checks an update before it is zipped: duplicated passages, stale rules, version, changelog. The saved SKILL.md held eleven passages two or three times after three sessions had added their lessons; they are removed.
- **Open questions**: limit raised from 300 to 900 characters, `openq --add` keeps the scorer's questions (`swarm.py`). Cells had reported questions cut mid-sentence in rounds 13 and 11.
- **A closed pipe no longer prints a traceback** (`swarm.py`).
- **Operating rules**: the dispatch window is a hard rule (12 cells at once on 2 cores and 8 GB had a process killed in round 9); subagents cannot start subagents, so a round cannot be delegated; side stores can go offline, so write into the run folder first; send the full archive at every gate.
- **Cost figures** merged from two runs into one bullet.

## Version 2 - December 2026 - Water Programming run

Restarts, disk space, merge lag at the build gates, check alignment, carry-forward by owner decision, `openq` behaviour, the 10-minute autonomy timer, the self-improvement loop.

## Version 1 - December 2026

First version: seven gates, sealed exams, referee, genomes, crowd bench, explainer film.
