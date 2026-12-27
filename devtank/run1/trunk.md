# Trunk - gate G5 BUILD, after round 24

The swarm's shared canon: the 20 most valuable accepted entries, rebuilt every round, plus 4 open slots. Everything else accepted is on the whiteboard.

## Kept
- E0119 [probe] Screen inventory: 88 of 94 screens are mockup data on E0117 - On E0117's live staging stack, 94 enumerated screens against the 55 features give 5 that show server data after an action, 1 input path (command bar to /say) and 88 stand-ins (15 with an existing route they never use); the page calls no API on load, so after a reload 0 screens show a waiting decision. Drift: 61 s and 133 s after Ask (two runs, mock-realm server) the page says job J1 is done while the server still holds it queued with D1 open. The base fails the check with 149 problems (no inventory); with it, 0 problems and 7 of 7 planted breaks caught.
- E0120 [data] L1: staging stack serves the interface; browser loads it clean - On E0117 the page needed a Bearer header no browser sends and linked Google Fonts; this change adds a Keycloak sign-in page with HttpOnly cookie and renewal, serves Inter 500 and 600 and DM Mono itself, and sets a same-origin content security policy. Headless Chromium on the live stack passes 17 of 17 (47 app windows, 12 themes, no console errors or warnings, 0 outside requests), 10 of 10 unit plants and 8 of 8 live plants go red, tests give 760 passed, 10 skipped, and smoke gives 60 passed, 0 failed in two runs (51, then the 9 workspace checks cut off by my time limit). Limits: 5 artwork files the mockup asks for are not in the spec bundle and are dashed boxes or blank stand-ins; no host port is published, so the check reaches the stack through a loopback forwarder to the container address (works on Linux, not on the Mac); screens still show mockup demo data; restart check, kill check, meeting join, and Mac not run.
- E0122 [law] A question is a job; its answer is data, never a command - L3 was not met on E0117 (Ask took one fixed sentence, and no job asked the model service); now a sentence starting with no command word becomes a job (gate, budget, model call with no engine lock held, done only on the model's done report), shown in Work with 6 Ledger events, while command words are still executed or refused and no answer is fed back to approve or send. Live on the staging stack with the stand-in model: 3 API checks and 5 browser checks pass (typed in the served Ask box), 42 new tests and 8 of 8 planted breaks, 795 tests passed and 10 skipped. Predicts: an answer saying 'approve D2' releases nothing, and a restart mid-answer fails the job without calling the worker; limits: no fact check, the browser test injects the sign-in token, /model/ask still reaches the model with no job, and an unknown non-command sentence now goes to the model instead of being refused.
- E0123 [law] Brand holds at the door: served bytes rewritten, every screen walked - E0117's served page asked Google for 2 font sheets and showed Figtree, Inter 400 and 700, and lists without the last comma; one door rule (aurora_slice/brand.py: local fonts only, CSP, weights rewritten to 500 or 600, 28 listed replacements) plus a Chromium walk of 111 screen states gives 0 outside requests, 0 off-brand families or weights, 0 em dashes, 0 copy slashes, and 0 unreviewed comma candidates on the live staging stack, with 9 of 9 planted breaks caught and 757 tests passing, 10 skipped. A computed 'Inter' is not enough: with Latin faces only, Cyrillic words on the language screens fell back to another font, so the rule checks letter coverage too. Not covered: canvas text, Arabic (system font), whether data is set in DM Mono, commas outside English; 4 missing mockup images still log 404s (L1).

## Open slots
- The setup wizard screen writes nothing to the server today. Starting from an empty staging stack, can a person drive the wizard in a browser to create the workspace, the first Admin in Keycloak, at least two desktops, and the model setting, and can a second Keycloak user then sign in through the served sign-in page and see only the desktops they belong to? Save the browser run, the Keycloak and service state before and after, and a planted break that goes red.
- Workspace settings such as air-gapped mode and the model are read once at slice start and are not written to the Ledger. Make Settings one served screen backed by a settings API: show that one change made there takes effect on every desktop without a restart, is recorded exactly once in the workspace chain, and is still in force after a full stack down and up. Save the live run with counts per desktop and a planted break.
- Every Admin center screen shows mockup data, and no route lists users, roles, desktops, or budgets. Add read routes backed by Keycloak and the services, fill the Admin center from them on the live stack, and show that a role change or a budget change made in that screen is enforced by the API on the very next call (a refused or allowed request you can count). Keep the second-person rule off and do not depend on it.
- No served screen has been checked in Arabic. Can the interface switch between English and Arabic on every served screen, with right-to-left layout, an Arabic face served by the stack itself, and no untranslated strings on Ask, Work, Decide, and Ledger? Measure in Chromium at 1280 by 800 and at phone width: count untranslated strings, elements that overflow, and screens whose direction stays left-to-right, and plant one break of each kind.

## Canon from earlier gates (settled; full text in gates/)
- E0065 [law] Workers draft, AURORA sends the approved bytes: L1 slice runs  (G3)
- E0092 [law] Staging health checks test what the next service needs, not liveness  (G4)
- E0086 [data] MASTER: merged slice, reject recovery repaired, four slots closed  (G3)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project  (G2)
- E0098 [law] One engine per desktop: two jobs at once stay isolated  (G4)
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171  (G2)
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters  (G2)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0117 [data] MASTER: E0112 plus E0114, E0115, second-person rule off by default  (G4)
- E0084 [law] Worker port: 12 conformance rules; the checker never asks the worker  (G3)
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping  (G2)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0096 [data] Slice posts to real Buzz: agent in private stream, read back  (G4)
- E0082 [data] Budget stops a job before its first effect, warns at 80  (G3)
- E0072 [law] A worker's own request is refuse-only: injected send stays inside  (G3)
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates  (G2)
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0  (G2)
- E0041 [law] Setting law: lock, else set value, else default; locks persist  (G2)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0115 [probe] One workspace chain anchors desktop chains; rollback and divergence caught  (G4)
- E0114 [data] Kill after send, Buzz down at restart: desktop stranded forever  (G4)
- E0095 [probe] Slot 4 closed: agent joins LiveKit, raised budget resumes job  (G4)
- E0097 [data] Two desktops, two jobs at once: 87 of 87 live checks  (G4)
- E0081 [data] L3 passes light and dark, two Scapes, Signature: 6 of 6  (G3)
- E0064 [data] L3 slice passes in Chromium: 11 events, bell, glow, sweep  (G3)
- E0049 [probe] Spec Kit analyze: 372 contradictions in E0047, fixed master gives 0  (G2)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (G1)
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (G1)
- and 50 more, listed in the gates/ canon files
