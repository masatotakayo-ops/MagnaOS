# Round 24 - gate G5 BUILD

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 6, rejected 0, refuted 0, pruned 0. Active entries: 10.
Validation score: 38 / 100

Accepted:
- E0124 [data] MASTER: first G5 build, Work, Decide, Ledger screens live  (gain 2)
- E0125 [data] MASTER: served sign-in, Ask jobs, live Work, Decide, and Ledger  (gain 2)
- E0126 [data] Wizard sets up an empty stack: accounts, desktops, model  (gain 2)
- E0127 [data] Live Settings screen: one change, every desktop, survives down and up  (gain 2)
- E0128 [law] MASTER: G5 merge; a card shows only the server's state  (gain 2)
- E0129 [law] Offer a setting only if read where it acts, at use  (gain 2)

Open questions:
- On the leading build, Work, Decide, and Ledger read GET /board, but no screen shows what happens when the service behind it stops. Stop the slice or a backing service mid-session and show, in the browser, that each live screen turns to a clear unavailable state with no stale or invented data, then recovers. Also count how many of the remaining screens still show mockup sample data and wire the next most used one to its API.
- The wizard (E0126) and the one-place Settings screen (E0127, E0129) were each shown on separate copies, not in the leading build, which has no /setup or /settings route. Fold both into one tree on the current master and show, on one fresh stack, wizard from empty, a second person signing in to only their desktops, and a Settings change that reaches every desktop and survives a full down and up.
- There is no Admin center screen anywhere on the board. Build one served screen that lists users, desktops, roles, and budgets read from Keycloak and the services on the live stack, make one role change and one budget change there, and show the API enforces each at once (a refused call before, an accepted call after, or the reverse), with a planted break that turns the check red.
- No entry shows the served interface in Arabic. Add an English and Arabic switch that reaches every served screen, with right to left layout in Arabic, and check in Chromium at 1280 by 800 and at phone width that core screens have no untranslated strings and no element overflows, with Arabic set in a font the stack serves. Also show, for a Member without approval rights, that Decide shows no approve control.
