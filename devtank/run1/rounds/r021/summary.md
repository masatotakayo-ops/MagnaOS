# Round 21 - gate G4 DESIGN

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 1, rejected 0, refuted 0, pruned 0. Active entries: 21.
Validation score: 100 / 100

Accepted:
- E0115 [probe] One workspace chain anchors desktop chains; rollback and divergence caught  (gain 2)

Open questions:
- The desktop Ledgers are anchored by a workspace top chain, but entries written after the last anchor, and a rollback of the top chain and a desktop chain together, are not detected because nothing outside the server holds a copy. Design and prove an outside anchor (for example a digest pushed to a second store or to the Owner on a schedule): show on the live stack that a joint rollback and a truncated tail are each caught, give the gap in entries or seconds that can still be lost, and list the failure modes of the anchor itself.
- A send whose relay connection drops at the read-back, with no crash, still ends the job in 'replan', and a relay that hangs rather than stops has never been tested. Make both cases end held with a Decide item and send exactly once after recovery: on the live stack, freeze the Buzz container (docker pause) during a send and separately cut the read-back reply, and report for each the job state, the Decide items, the relay message count before and after, and how long until the person is told.
- On real Buzz an outsider's query of a private stream still returns 200 with an empty list, relay membership is not required, and a person who joins a desktop after its group was set up is never added. Fix these from outside Buzz, through its public settings and AURORA's adapter, so an outsider gets a refusal and a late joiner appears in the group only after a gated approval, and prove each on the live relay with a before and after member and message count.
- Meetings record only an agent's media join: people's joins, leaving, and meeting end write nothing to the Ledger, and a join that arrives while the slice is down past LiveKit's webhook retries is lost. Design and prove meeting attendance end to end: record person joins, leaves, and meeting.end from LiveKit's signed webhooks, reconcile missed events against LiveKit's room and participant list after a slice restart, and show live counts with one join made while the slice is stopped.

Problems:
- no submission from: c002, c003, c004, c005, c006

GATE REVIEW DUE: validation score 100 is at or above 80.
