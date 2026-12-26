# Round 8 - gate G2 CONTRACTS

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 6, rejected 0, refuted 1, pruned 0. Active entries: 10.
Validation score: 92 / 100

Accepted:
- E0043 [data] MASTER: E0038 plus four repairs, 91 of 91 breaks  (gain 2)
- E0044 [probe] Path probe: fixed adapter still writes .claude/settings.json; repair enclosed  (gain 2)
- E0045 [data] Typed, read-through settings: wrong values refused 92 of 92  (gain 2)
- E0046 [data] All mockup emit sites now pass the payload check, zero exceptions  (gain 2)
- E0047 [data] MASTER: G2 merged, four open slots closed, 88 of 88 breaks  (gain 2)
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters  (gain 2)

Refuted or replaced: E0038

Open questions:
- In the merged master's AgentVerse file adapter, an Owner write_file to a relative dot path such as .claude/settings.json, .ssh/authorized_keys, or .bashrc still reaches the mock cloudd, because agentd resolves relative paths against the engine's HOME. Bring a refusal for dot names (direct or through links) into the master adapter, add tests that send these spellings over the socket and expect zero requests, and show that the existing suite and planted breaks still pass.
- The master's front builds a Principal from an RS256 token, but some bad tokens are only refused if every claim type and date is checked at the door, and adapters pass no clock to the permission check, so a guest whose access has ended may still get a write through. Bring door checks for claim types, token type, and guest end date into the master front, with tests showing zero adapter calls for each case and an ended guest's write_file refused.
- There is no single test in the contracts that puts a Viewer and an Owner against the same workspace-scope setting and shows the Viewer refused and the Owner accepted, nor one that shows a delegated desktop admin can change a desktop setting but not a workspace one. Add these tests to the settings and permission suites, each with a planted break that makes it fail, and report the counts.
- Of the 49 event types in the contract, 24 were never produced by the running mockup, and at least one decision toast (git push) has no matching decision.done. Drive the mockup flows that should emit the untested types (meetings, messages, setup, settings, Evolve, and the oven and git push toasts), capture the real payloads, and report how many types are now seen live and accepted by the typed check, and which remain unseen and why.

Problems:
- 2 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)

GATE REVIEW DUE: validation score 92 is at or above 80.
