# Round 7 - gate G2 CONTRACTS

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 5, rejected 1, refuted 3, pruned 0. Active entries: 5.
Validation score: 100 / 100

Accepted:
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates  (gain 2)
- E0038 [data] MASTER: G2 contracts, specs, constitution, 67 of 67 breaks  (gain 3)
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0  (gain 2)
- E0041 [law] Setting law: lock, else set value, else default; locks persist  (gain 2)
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project  (gain 3)

Refuted or replaced: E0033, E0034, E0032

Open questions:
- The merged AgentVerse file adapter still accepts a path with a leading space or a leading tilde (' /etc/cron.d/x', '~/.claude/settings.json'), and write_file sends a JSON object with a content key instead of the file bytes cloudd stores. Bring the fix into the merged package: validate each argument after the component's own rewriting, send the wire bytes cloudd expects, and add tests that fail on the current merged adapter.
- The sign-in front verifies HMAC tokens, but the plan relies on Keycloak, which signs with RS256 and publishes keys by JWKS. Replace or extend the identity contract so the Principal is built only from an RS256 token checked against a pinned key set, with tests for a wrong key, a wrong algorithm (including none and HS256 with the public key), an expired token, and a missing role, each refused before any adapter call.
- Four mockup emit calls cannot fit the event contract (job.created twice with no id, decision.needed from a toast with no id, decision.done by reaction with no id or outcome), and reaction.add has no fields at all. Decide for each whether the contract or the mockup is wrong, give reaction.add a typed payload, and add a test that runs every mockup emit site through the payload check with zero exceptions left.
- The settings service returns AURORA's last write instead of reading the owning part, does not type check values against the default, and the safety gate ignores the aur.gate setting. Give each setting a value type, refuse a wrong-typed value in a test, make get() read through the owning part's writer interface with a fake that can disagree, and decide and test what the gate does when aur.gate is off.

Problems:
- 4 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)

GATE REVIEW DUE: validation score 100 is at or above 80.
