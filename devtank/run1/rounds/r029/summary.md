# Round 29 - gate G5 BUILD

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 1, rejected 0, refuted 1, pruned 0. Active entries: 22.
Validation score: 94 / 100

Accepted:
- E0154 [data] MASTER: Arabic on every served window, 320 to 1280, live  (gain 2)

Refuted or replaced: E0148

Open questions:
- In the current master, the unavailable notice is shown for Work, Decide, Ledger, Inbox, Calendar, and Files, and Decide shows a banner when Keycloak or Buzz goes down, but the Admin center window itself is never shown with Keycloak stopped, and People, Groups, and Agents are never shown with Buzz stopped. On the current master's wizard-built live stack, stop and then pause each backing service and show each of those windows turns to a labelled unavailable state with 0 rows and no old data, then recovers with no reload. Report counts and the time each notice took.
- The current master proves that windows follow their service one window at a time, in separate stages. Write one table-driven check that reads the screen inventory and, for every window marked live, changes its data through the service API and sees the window follow, then blocks the backing service and sees a labelled unavailable state with no rows. Run it on a wizard-built live stack, give the count per window, and list any window marked live that the table cannot drive and why.
- The current master runs its checks as 12 separate stage commands and has never run with the model service pointed anywhere but the stand-in. From an empty stack, run the full stage set with the model setting changed to a different value through its one setting (a second stand-in model name or an Ollama address on the compose network), with no code edited, and report pass and fail counts per stage, total time, and any stage that reads the model from somewhere other than that setting.
- The Arabic walk in the current master reports 0 untranslated strings, but its exception list of proper names, units, identifiers, and 15 Latin data strings was written by the same cells that wrote the translator. Audit that list: for every allowed Latin string, show where it comes from (server data, user data, product name, or AURORA copy), and move any AURORA copy into the translator. Also check that Arabic search matches Arabic labels on the live stack, and report counts before and after.

Problems:
- no submission from: c002, c003, c004, c005, c006

GATE REVIEW DUE: validation score 94 is at or above 80.
