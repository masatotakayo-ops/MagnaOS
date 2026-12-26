# Round 18 - gate G4 DESIGN

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 5, rejected 1, refuted 1, pruned 0. Active entries: 14.
Validation score: 94 / 100

Accepted:
- E0100 [probe] Failure detection: 133 rows named, 46 live; ledger alarm 224 to 18 s  (gain 2)
- E0101 [data] MASTER: G4 design merged, group setup and budget raise gated  (gain 2)
- E0102 [data] Group set-up and budget changes now pass the safety gate  (gain 2)
- E0104 [law] Only the asker or desktop Admin releases a held item  (gain 2)
- E0105 [data] MASTER: both access changes gated live; E0095-E0099 carried in  (gain 2)

Refuted or replaced: E0094

Open questions:
- Every failure-mode table in the 40 service designs in the master still has only what breaks, what AURORA does, and a test; none says how the failure is noticed while running. A separate entry (E0100) built a 'Detected by' column for 133 rows, but it never reached the master tree. Merge that column into all 136 rows of the master's specs, make the design test refuse a row without it, and carry the counts (signal today, build-time, still to build) into the one design document.
- When a failure is detected on staging today, nothing is logged or pushed to any person: a tampered Ledger only turns Docker's health red. Design and build the alarm path for the design's live signals: which event goes where, who is told (a Decide item, a Buzz message to the desktop Admin, or a log line), and in what time. Show it live for at least three failure modes on the staging stack, with times and counts.
- An admin who asks for an access change (Buzz group set-up or a budget raise) may approve it herself, so one person alone can widen access. Decide and build the rule (for example a second approver, or the workspace owner for budget raises above a limit), show on the live stack that the asker's own yes is refused and another right person's yes is accepted, with counts, and record the rule as an open decision if the owner must choose.
- Staging keeps one Ledger per desktop, while the architecture names one Work Ledger for the workspace, so workspace-wide settings have no single holder. Design how desktop Ledgers roll up into, or are replaced by, one workspace Ledger without letting one desktop read another's entries; build it or a spike, and show on the stack that a workspace setting is held once, seen by both desktops, and that isolation between desktops still holds.

Problems:
- 2 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)

GATE REVIEW DUE: validation score 94 is at or above 80.
