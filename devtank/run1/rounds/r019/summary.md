# Round 19 - gate G4 DESIGN

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 5, rejected 1, refuted 1, pruned 0. Active entries: 18.
Validation score: 100 / 100

Accepted:
- E0106 [data] MASTER: refusals signed, Buzz outage survived, detection column folded  (gain 2)
- E0107 [data] MASTER: desktops are a list; relay outage no longer strands jobs  (gain 2)
- E0108 [data] Desktops come from realm groups: personal plus fourth, live  (gain 2)
- E0109 [data] Buzz outage: send held again, then sent exactly once  (gain 2)
- E0110 [law] A meeting join is LiveKit's signed webhook, not a token or socket  (gain 2)

Refuted or replaced: E0105

Open questions:
- In the current master, an admin who asks for an access change (a Buzz group set-up or a budget raise) may approve it herself, so one person alone can widen access. Decide and build the rule (for example a second approver, or the workspace owner above a limit), show on the live staging stack that the asker's own yes is refused and another right person's yes is accepted, with counts, record any choice the owner must make as an open decision, and carry the result into the master's design document.
- Detection in the master is only named: 51 of 138 failure rows have a live signal and none is pushed to any person (a tampered Ledger only turns a Docker health check red). Design and build the alarm path for the live signals: which event goes where, who is told (a Decide item, a Buzz message to the desktop Admin, or a log line), and how fast. Show it on the staging stack for at least three failure modes, with times and counts, and update the master's detection counts.
- Two proven pieces never reached the current master: E0106 signs every refused approve or deny as one policy.block Ledger entry, and E0110 records a LiveKit join as one meeting.join from the signed webhook. The master still says refusals leave no Ledger entry and a join is not an event. Merge both into the master tree on top of its list of desktops, keep its 44 smoke checks green, and show live counts for each (refusals signed, joins recorded, forged webhook refused), plus whether refusal entries need a rate limit.
- A person who joins a desktop after its Buzz group was set up is never added to that group, and every new desktop's group always includes the workspace admin, so membership drifts from the realm. Design and build the sync: when a realm group gains or loses a member, the desktop's Buzz group follows through the safety gate, an agent's membership is kept, and a removed person can no longer read the group. Show it live on the staging stack with a joiner and a leaver, with member counts before and after.

Problems:
- 1 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)
