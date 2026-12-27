# Round 22 - gate G4 DESIGN

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 2, rejected 0, refuted 2, pruned 1. Active entries: 20.
Validation score: 100 / 100

Accepted:
- E0116 [data] MASTER: E0112, E0115, E0114 repaired, second-person rule off  (gain 2)
- E0117 [data] MASTER: E0112 plus E0114, E0115, second-person rule off by default  (gain 2)

Refuted or replaced: E0112, E0113

Open questions:
- On real Buzz an outsider who queries an AURORA private stream still gets 200 with an empty list rather than a refusal, relay membership is not required, and a person added to a desktop after its group was set up never joins the group. Close these from outside Buzz, through its public settings and AURORA's adapter: an outsider must get a refusal and a late joiner must appear only after a gated approval. Prove each on the live relay with member and message counts before and after, and add the rows to the Buzz failure table.
- The second-person rule for access changes is one environment setting read only at slice start: it cannot be changed by asking AURORA, the change is not written to the signed Ledger, and it does not pass the safety gate. Make it a workspace setting with one holder that an Owner changes by asking, held for approval, recorded as a signed Ledger entry, and in force on every desktop without a restart. Show it live: off, then on through a request, own yes refused, second admin accepted, and the entry read back after a stack restart.
- The restart check passes only when it runs after the smoke run and fails on a fresh stack, so the proof that jobs, Decide items, and the Ledger survive a full stop depends on state another script left behind. Make the restart proof self-contained: it creates its own held jobs and Decide items on at least two desktops, stops and starts the whole stack, and checks counts against an anchor it kept itself. Run it on a fresh stack twice and report entry, job, and item counts before, after, and after approval.
- Desktop Ledgers are anchored by a workspace top chain, but entries after the last anchor, and a rollback of the top chain and a desktop chain together, go undetected because nothing off the server holds a copy. Design and prove an outside anchor (for example a digest sent on a schedule to a second store or to the Owner): show live that a joint rollback and a cut tail are each caught, state how many entries or seconds can still be lost, and list the anchor's own failure modes with detection and handling.

Problems:
- 1 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)
- no submission from: c003, c004, c005, c006

GATE REVIEW DUE: validation score 100 is at or above 80.
