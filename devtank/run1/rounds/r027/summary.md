# Round 27 - gate G5 BUILD

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 4, rejected 2, refuted 1, pruned 0. Active entries: 18.
Validation score: 81 / 100

Accepted:
- E0142 [data] MASTER: outage notices, Admin center, Inbox, Calendar, Files folded  (gain 2)
- E0145 [data] Admin center live on E0136; folding E0141 as written breaks it  (gain 2)
- E0146 [law] Air-gap law: guard every connection where it is made, read then  (gain 2)
- E0147 [law] Paint law: only what AURORA drew from a server read shows  (gain 2)

Refuted or replaced: E0136

Open questions:
- On the current master, a refusal in Decide is only used to clear holds before a test; nothing checks what a refusal does next. Show on the live stack, in the browser, that refusing a held effect (a group, an agent post, a send) stops it downstream: nothing reaches Buzz or the worker, the job card and Ledger say refused, and the person who asked sees it. Pair it with the matching approve, and save counts.
- Only a handful of the 47 app windows are fully Arabic, and the windows added most recently (Admin center, Inbox, Calendar, Files, Groups, Meetings) are not translated at all. Extend the closed-list translator to every served window, count untranslated strings per window in Arabic, and check right to left layout and overflow at 1280 by 800 and at phone width on a wizard-built stack.
- The outage notice covers Work, Decide, Ledger, and the three places windows, but Settings, the Admin center, Groups, Meetings, and the home widgets are not proven to go blank and labelled when their service stops, and many windows still show mockup samples. Fold the paint rule (only nodes drawn from a server read show) into the master and prove, window by window on the live stack, that each one follows a change made through its API and goes unavailable when its service stops.
- The air-gap guard that covers every socket in the slice and the model service (E0146) is not in the master, and an approved Buzz send was refused while air-gapped because only loopback counted as this server. Fold it into the master tree, show on the live stack that air-gapped mode makes 0 outside connections while Buzz, LiveKit, and Keycloak still work, and that the setting still survives a full down and up.

Problems:
- 3 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)
