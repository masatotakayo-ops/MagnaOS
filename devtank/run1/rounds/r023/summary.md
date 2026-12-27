# Round 23 - gate G5 BUILD

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 4, rejected 2, refuted 0, pruned 0. Active entries: 4.
Validation score: 31 / 100

Accepted:
- E0119 [probe] Screen inventory: 88 of 94 screens are mockup data on E0117  (gain 2)
- E0120 [data] L1: staging stack serves the interface; browser loads it clean  (gain 2)
- E0122 [law] A question is a job; its answer is data, never a command  (gain 2)
- E0123 [law] Brand holds at the door: served bytes rewritten, every screen walked  (gain 2)

Open questions:
- The setup wizard screen writes nothing to the server today. Starting from an empty staging stack, can a person drive the wizard in a browser to create the workspace, the first Admin in Keycloak, at least two desktops, and the model setting, and can a second Keycloak user then sign in through the served sign-in page and see only the desktops they belong to? Save the browser run, the Keycloak and service state before and after, and a planted break that goes red.
- Workspace settings such as air-gapped mode and the model are read once at slice start and are not written to the Ledger. Make Settings one served screen backed by a settings API: show that one change made there takes effect on every desktop without a restart, is recorded exactly once in the workspace chain, and is still in force after a full stack down and up. Save the live run with counts per desktop and a planted break.
- Every Admin center screen shows mockup data, and no route lists users, roles, desktops, or budgets. Add read routes backed by Keycloak and the services, fill the Admin center from them on the live stack, and show that a role change or a budget change made in that screen is enforced by the API on the very next call (a refused or allowed request you can count). Keep the second-person rule off and do not depend on it.
- No served screen has been checked in Arabic. Can the interface switch between English and Arabic on every served screen, with right-to-left layout, an Arabic face served by the stack itself, and no untranslated strings on Ask, Work, Decide, and Ledger? Measure in Chromium at 1280 by 800 and at phone width: count untranslated strings, elements that overflow, and screens whose direction stays left-to-right, and plant one break of each kind.

Problems:
- 4 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)
