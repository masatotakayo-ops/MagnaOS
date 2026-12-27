# Round 20 - gate G4 DESIGN

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 3, rejected 0, refuted 1, pruned 0. Active entries: 20.
Validation score: 100 / 100

Accepted:
- E0112 [data] MASTER: E0107 plus signed refusals, meeting join, second-person approval  (gain 3)
- E0113 [data] MASTER: E0107 plus signed refusals, meeting joins, safer resend  (gain 2)
- E0114 [data] Kill after send, Buzz down at restart: desktop stranded forever  (gain 2)

Refuted or replaced: E0107

Open questions:
- The staging design keeps one signed Ledger, one Decide board, and one engine per desktop, while the architecture names a single Work Ledger for the workspace. Design and prove, on the live stack, how a workspace-wide setting or a cross-desktop query gets one holder and one verifiable history without breaking the per-desktop isolation already shown: say whether it is one chain with desktop scoping or a top chain anchoring the desktop chains, and give the failure modes of whichever you pick.
- A signed-in Viewer can write 12 to 17 signed refusal entries a second into a desktop's Ledger, and the Ledger health check slows from about 5 seconds to over 10 near 2,000 entries. Propose a rate limit or summarising scheme that keeps every refusal accountable, add it to the register as an owner decision if a threshold must be chosen, and show live numbers: entries written, health check time, and that a genuine refusal is still recorded during a flood.
- Of the 147 failure modes in the service designs, 81 name a detection signal that is still to build and 75 have no written test. Pick the ten that would hurt a staging user most (data loss, a silent stop, or an effect slipping past the gate), build the named signal for each, and show on the live stack that each one fires and reaches a person or the health check, with the time from fault to signal.
- On real Buzz, relay membership is not required, an outsider's query of a private stream returns 200 with an empty list instead of a refusal, the agent add policy is not owner_only, and a person who joins a desktop after its group was set up is never added. Close these from outside Buzz through its public settings and AURORA's adapter, and prove each on the live relay with a before and after count.

Problems:
- no submission from: c003, c005, c006

GATE REVIEW DUE: validation score 100 is at or above 80.
