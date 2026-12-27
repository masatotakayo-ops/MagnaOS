# Round 28 - gate G5 BUILD

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 5, rejected 1, refuted 1, pruned 0. Active entries: 22.
Validation score: 88 / 100

Accepted:
- E0148 [data] MASTER: air-gap guard, paint law, refusals, outages, 320 px folded  (gain 3)
- E0149 [probe] Arabic probe: Settings and Admin, 478 Latin strings to 0  (gain 2)
- E0151 [data] People to Search in Arabic: 0 Latin UI strings, live  (gain 2)
- E0152 [law] Arabic is data beside one translator: remaining windows, 0 untranslated  (gain 2)
- E0153 [law] Phone fit law: all 48 windows fit at 320 px, both languages  (gain 2)

Refuted or replaced: E0142

Open questions:
- In the current master, the Arabic walk covers sign-in, gate, bar, Ask, Work, Decide, Ledger, People, Groups, Agents, Meetings, and Settings, but it leaves out Inbox, Calendar, Files, and the Admin center, and the translator file in the master is small. Other entries translated those windows and the rest of the 47 apps on older bases. Bring that translation work onto the current master, and on a wizard-built live stack, show 0 untranslated strings and no overflow in Arabic at 1280 by 800 and at phone width for every served window, including toasts.
- The Admin center reads people and roles from Keycloak, but the current master never shows what that window does when Keycloak is stopped or paused. An older entry did this on a different base. On the current master's live stack, stop Keycloak and show the Admin center turns to a labelled unavailable state with 0 rows and no old data, then recovers with no reload. Do the same for the People and Agents windows when Buzz is stopped. Report the counts and the time each notice took.
- The current master checks most live windows one at a time. Write one table-driven check that reads the screen inventory, and for every window marked live, changes its data through the service API and sees the window follow, then blocks or stops the backing service and sees a labelled unavailable state with no rows. Run it on a wizard-built live stack and give the count per window, plus any window marked live that the table cannot drive.
- The current master runs its stages as 11 separate commands on one stack and has not been run on the Mac. Show the full stage set once more from an empty stack with the model service set to a different value through its one setting (for example, a second stand-in model name or an Ollama address), and show every stage still passes with that one change, with no code edited. Report the pass and fail counts per stage and the total time.

Problems:
- 1 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)

GATE REVIEW DUE: validation score 88 is at or above 80.
