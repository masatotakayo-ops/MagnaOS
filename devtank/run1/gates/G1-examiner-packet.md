# Examiner packet - gate G1 INVENTORY

You are the examiner for a sealed gate review. You are not a cell, a referee or a scorer of this run. Run folder: /home/user/MagnaOS/devtank/run1

Goal of the gate: Establish what each adopted component really provides and what is missing: clone it, build or run what can run here, read its interfaces and licence, and map every feature in the specification (mockup, coverage document, engine document) to a component or a named AURORA service. End in the exact gap list.

Read `charter.md`, `gates/G1-active.md` (every entry under review now). The full text and evidence of each entry is in `board/entries/<id>.md`, and the scripts they cite are under `bench/`. Re-run scripts on a copy in /tmp, never in place, one at a time; the machine has 4 processor core(s).

This gate ends in one gap matrix. The artifact under review is the newest accepted MASTER entry: E0013, files under `bench/r003/w0563/MASTER.md`. Judge that single artifact against every check; the other entries are supporting evidence only, and something that exists only in another entry does not count as being in it.

## Sealed checks

6 of 7 must pass, and no kill criterion in the charter may be met.

- S1: The licence of LiveKit agents and of Tauri are stated correctly with file paths, and any GPL or LGPL parts installed by NOCA are listed  How: inspect the clones  Pass if: all named with paths; fallback: if NOCA installs nothing GPL in its manifests, the row says so with the manifest path
- S2: For the meetings feature, the matrix cites LiveKit source or agents paths that show an agent can join a room as a participant  How: grep the livekit and agents clones  Pass if: a real path that shows it; fallback: the agents examples folder
- S3: For the desktop agent feature, the matrix shows Skyfall's MCP tool list from its source and Freefall's message format from its source  How: open the cited files  Pass if: both cited correctly
- S4: For the settings and Admin center features, the matrix names which parts Keycloak and AgentVerse already provide and which AURORA must write  How: check the rows against the architecture document  Pass if: both parts named for both features
- S5: Six rows marked covered, chosen by the examiner at random, reproduce from their evidence  How: run or open each  Pass if: at least five of six reproduce
- S6: The gap finder on the final master reports zero features missing from the matrix and the counts match  How: run gapfind.py  Pass if: no row reported as not in the matrix
- S7: No row claims a capability that the cited path does not show  How: spot check eight rows  Pass if: at most one of eight wrong

For each sealed check: test it yourself (run the scripts, recompute independently, or open the source), then mark PASS or FAIL with a one or two sentence reason and the numbers you got. A check you could not test counts as FAIL. Then check every kill criterion in the charter and state for each whether it is met. Write the report to `/home/user/MagnaOS/devtank/run1/gates/G1-examiner.md`, ending with one line in exactly this form: RESULT passed=<K> total=<N> killed=<yes|no>. Reply to the orchestrator with that one line only.
