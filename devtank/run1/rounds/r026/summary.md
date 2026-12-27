# Round 26 - gate G5 BUILD

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 4, rejected 2, refuted 3, pruned 0. Active entries: 15.
Validation score: 75 / 100

Accepted:
- E0136 [data] MASTER: wizard, Settings, Buzz, Meetings, Arabic on one stack  (gain 2)
- E0137 [probe] Backing probe: Inbox, Calendar, Files were mockup data; now served  (gain 2)
- E0138 [data] Service down: Work, Decide, Ledger show unavailable, no stale cards  (gain 2)
- E0141 [law] Role change law: the door refuses older tokens that disagree  (gain 2)

Refuted or replaced: E0130, E0132, E0133

Open questions:
- The leading build turns Groups and Meetings to an unavailable notice when their service stops, but its Work, Decide, and Ledger windows have no such state (a separate change did this on an older tree), and Settings still shows mockup sample people beside live rows, as do sidebar counts and desktop widgets. On the leading build, make every window that claims live data either show only server data or say plainly it is a stand-in, prove stop and recover on each on a live stack, and save the counts.
- The leading build proves an approve in Decide changes what happens next, but no saved check shows a deny doing so. On a wizard-built live stack, deny a held send, a held group set-up, and a held agent post, and prove each never reaches its target (Buzz, the worker, the Ledger shows a refusal), that the job ends in a clear state, and that a Viewer calling the approve and deny routes directly is refused. Add a planted break that lets a denied effect through.
- A served Admin center that demotes a person (old tokens refused at once) and lowers a budget (next jobs refused) exists only on an older tree, not in the leading build with the wizard, Settings, Buzz, and Meetings. Fold it into the leading build, list users and roles from Keycloak plus desktops and budgets from the services on a wizard-built stack, and prove a role change and a budget change are enforced by the API at once, with codes saved.
- Arabic covers only 9 core windows on the leading build, with 446 Latin-letter strings left elsewhere, toasts not scanned, and a rerun of the language stage gave 145 of 146 with a 409 console error, so it depends on run order. Extend Arabic and right-to-left to every served window (Admin, Inbox, Calendar, Files, People, Agents, Meetings, and Settings rows included), scan toasts, and show the language check passes twice in a row and from a fresh stack at 1280 by 800 and phone width.

Problems:
- 1 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)

GATE REVIEW DUE: the round budget for this gate (4) is spent.
