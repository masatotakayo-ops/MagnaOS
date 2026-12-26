# Round 13 - gate G3 SLICE

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 5, rejected 1, refuted 1, pruned 0. Active entries: 15.
Validation score: 79 / 100

Accepted:
- E0073 [data] Failed check now enters Replan; vanished evidence no longer strands jobs  (gain 2)
- E0074 [data] MASTER: G3 slice merges E0068-E0072 and closes four open slots  (gain 2)
- E0075 [data] Slice survives SIGKILL: 2331 double kills, no second send  (gain 2)
- E0077 [law] Jail the worker; its one port holds every unasked effect  (gain 2)
- E0078 [law] One setting governs approving a worker's own request, three values  (gain 2)

Refuted or replaced: E0067

Open questions:
- The slice's browser test runs the mockup in one colour scheme only. Show the full story (events in order, bell, held glow, sweep, Done and Replan columns) passing in headless Chromium with the mockup switched to dark and again to light, using the mockup's own theme switch, and report any element that is unreadable or missing in either.
- aurora_slice/core.py reaches into the stand-in worker directly (noca_mock.source() in verify near line 540, noca_mock.outbound, keep, hands) instead of going only through the Noca adapter. Remove those reach-ins and add a test that runs the same story against a second, independently written worker implementation behind the same adapter interface, with no change to the slice code (hash it in both runs).
- Budgets exist only in the contracts' job test; the slice's story never spends or checks a limit. Wire the job's money and request caps into the slice from the story configuration, and show in the Ledger and the interface a warning at 80 percent and a hard stop once the cap is passed, with the stopped job left in a recorded state a person can see in Decide.
- The Work Ledger cannot detect a rollback to an older signed head or a stolen signing key, by the master's own limits. Propose and test a remedy (for example an external head witness or counter kept outside the slice's folder) that refuses a ledger restored to an earlier valid head, and measure how many rollback points in a full story are caught.

Problems:
- 3 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)
