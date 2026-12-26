# Round 17 - gate G4 DESIGN

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 6, rejected 0, refuted 0, pruned 0. Active entries: 10.
Validation score: 81 / 100

Accepted:
- E0094 [data] MASTER: G4 design, staging on real Buzz, four slots closed  (gain 2)
- E0095 [probe] Slot 4 closed: agent joins LiveKit, raised budget resumes job  (gain 2)
- E0096 [data] Slice posts to real Buzz: agent in private stream, read back  (gain 2)
- E0097 [data] Two desktops, two jobs at once: 87 of 87 live checks  (gain 2)
- E0098 [law] One engine per desktop: two jobs at once stay isolated  (gain 2)
- E0099 [law] Restart is proven against an outside anchor, not chain verification  (gain 2)

Open questions:
- Each service design lists failure modes as what breaks, what AURORA does, and a test, but none says how the failure is noticed while running (which signal, check, event, or alarm fires, and who sees it). Add a detection column to every failure-mode table in specs/<service>/design.md and make the design test refuse a row without one, then carry the count of rows with a named detection into the master document.
- The staging run shows a budget stop and raise, but the warning at 80 percent of a desktop budget is only in unit tests. On the live stack, drive a desktop to 80 percent of its budget, show that budget.warn lands in the signed Ledger and that the person sees the warning in Decide or the interface, and carry the numbers into the one design document.
- The live two-desktop check proves a user cannot approve on the other desktop, but not that approval on the same desktop needs the right role. On the staging stack, add a same-desktop user without approval rights who tries to approve and deny each held item, and an Admin of the right desktop who can; report counts of refused and accepted attempts in the master document.
- Two effects skip the safety gate in staging: setting up the Buzz private stream for a group, and raising a desktop budget. Route both through the gate as gated adapter calls (held, approved once, recorded in the Ledger), show on the live stack that an unapproved attempt changes nothing, and state the result and its numbers in the design document.

Problems:
- 2 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)

GATE REVIEW DUE: validation score 81 is at or above 80.
