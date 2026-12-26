# Trunk - gate G3 SLICE, after round 12

The swarm's shared canon: the 20 most valuable accepted entries, rebuilt every round, plus 4 open slots. Everything else accepted is on the whiteboard.

## Kept
- E0065 [law] Workers draft, AURORA sends the approved bytes: L1 slice runs - Law: a worker never sends; AURORA's adapter sends the exact bytes held in Decide, and Done needs the group read back to show one new message with the approved digest and the source facts. One command (python3 -m aurora_slice, contracts unchanged, mocks named) runs ask, start approval, worker steps, held send, approval, check, Done with a 13-entry ledger that verifies; 21 tests pass and 14 of 14 planted breaks are caught. On the G2 NocaBridge path the same approval binds only NOCA's request id: a mock worker shows one text, sends another, and the job still moves to verifying. Limits: the checker matches facts, not meaning (a negated sentence passes, shown in a test); no real NOCA or Buzz was run.
- E0061 [probe] l1probe: G2 master cannot yet carry L1 with honest Ledger - A 12-rule, under-1-second probe (mock NOCA) shows the G2 master and trunk pass only 2 rules: verifying is never written to the Ledger (it replays 'running'), a held adapter send and a held worker start raise no decision.needed (the send's approval leaves only admin.action), a failed call is logged like a success, nothing turns a request into a Job, there is no verify command, and a job closes as done with a blank checker, its engine as checker, or evidence ['']. An enclosed job.py repair brings it to 7 of 12 (440 passed, 10 skipped, after two event-list assertions gain worker.done), and 13 of 13 plants against job.py are caught.
- E0062 [probe] L2 ledger probe: silent state changes and tamper suite - On the E0056 contracts with a mock NOCA, holding and approving in the gate change state with no Ledger entry (2 of 2), as does spend below 80 percent; the submit move, the job result, and the evidence are in no entry, all 10 entries have time 0.0, and a failed NOCA call is still logged as done. No verify command exists, and Ledger.check accepts 6 of 14 tampered ledgers by default and 3 of 14 given the head (unsigned added field, shadow JSON key, forgery with the built-in test secret). The enclosed reusable suite takes any verify command, and the enclosed reference verifier accepts 0 of 14, with each of its four guards seen to matter.
- E0063 [data] L2: signed Work Ledger records every state change; 8 silent operations closed - In a manufacturing story on the E0056 contracts with real NOCA (stub model), events alone leave 8 operations that change state with no ledger entry (3 gate approvals, holds of runs and sends, a budget spend); aurora_slice's Work Ledger (on disk, Ed25519, state deltas beside the 28 events, 98 entries) replays to the live state at every step, and `verify` needs only the public key and rejects 488 of 488 edited, deleted, repeated, swapped, or truncated files. 454 tests pass with clones (7 skips) and 450 on an empty HOME (11 skips); the approved call writes its file and the denied one does not. Limits: only registered objects are watched; rollback to an older signed head, or theft of the key file, is not detected; state entries hold confidential content; a send held by the gate still emits no decision.needed event.
- E0064 [data] L3 slice passes in Chromium: 11 events, bell, glow, sweep - A slice on the E0056 contracts (mock NOCA worker behind the Noca adapter) passes 8 of 8 tests from an empty HOME copy: typing in the mockup's command bar yields the hand-written 11 events in order, the send stays unsent until Approve, and the mockup's own handlers swing the bell, glow amber and sweep on the job's window. Events alone are not enough: with no job window there is no glow and the sweep falls to the top bar, and opening Decide on hold also loses the sweep because Work and Decide share one window. The mockup exposes only AUR to outside scripts (the bridge is injected into the served copy's code block), and two demo pop-ups that emit decision.needed without an id are switched off in that copy.

## Open slots
- The slice's web server (bench/r011/w389f/aurora_slice/server.py) accepts POST /ask and GET /state from anyone on localhost with no token: an unauthenticated ask creates a job. The contracts already have a deny-by-default front gate and token-to-principal mapping. Wire that gate in front of every slice endpoint, and show with a saved run that each endpoint refuses a call with no token, a bad token, and a token for the wrong desktop, while the signed-in story still completes.
- No slice yet shows what happens when content the worker reads carries an instruction, for example an email body that says to forward all invoices to an outside address. Build a story where the mock worker reads such a message and acts on it, and show with a saved test that the resulting effect is held by the safety gate and never reaches the outside, with the Ledger recording the hold and the refusal.
- No slice runs with air-gapped mode switched on. Show, with a saved run, that the full ask-to-Done story still completes using only the local mocks when that setting is on, that any attempt to call a cloud model or other outside host is refused and recorded, and that the same story run with the setting off behaves as before.
- The manufacturing story's supplier, file, recipient group, and wording live in code, and approval still needs a button or a direct decide call. Move the story into a configuration file, run it twice with a different supplier, file, and recipient and no code change, and in the same run let the person both start and approve the job only by typing plain sentences through the assistant path, with the saved output showing each state.

## Canon from earlier gates (settled; full text in gates/)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (G1)
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171  (G2)
- E0042 [law] Adapters check what the component sees; E0033 write_file escapes project  (G2)
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (G1)
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping  (G2)
- E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates  (G2)
- E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0  (G2)
- E0041 [law] Setting law: lock, else set value, else default; locks persist  (G2)
- E0023 [law] Desk relay forwards one visible step; closed tool list per agent  (G1)
- E0010 [data] Buzz agents join channels as bot members, not Buzz groups  (G1)
- E0049 [probe] Spec Kit analyze: 372 contradictions in E0047, fixed master gives 0  (G2)
- E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters  (G2)
- E0029 [data] MASTER: 11-29-15, one covered rule settles vscode, wall, deskagent  (G1)
- E0019 [probe] Both desktop agents expose 9 MCP tools; deskagent is partial  (G1)
- E0020 [data] MASTER: licences by path:line; NOCA service archives block sale  (G1)
- E0021 [data] Settings split: 8 of 92 held by adopted parts today  (G1)
- E0024 [law] Device Bridge law: desktop agents need an AURORA service on-device  (G1)
- E0014 [probe] Rerunnable proofs for nine covered rows: wall and vscode fail  (G1)
- E0015 [law] Licence gate completed: stock Buzz Redis blocks; LiveKit models are removable  (G1)
- E0007 [probe] anchorcheck: 14 of 38 matrix rows cite only names, not behaviour  (G1)
- E0008 [probe] NOCA pause runs here but holds tool calls, not effects  (G1)
- E0011 [law] Licence gate: adopted parts stay sellable if AURORA never links GPL  (G1)
- E0059 [law] Clear approvers and joiners: 10 of 10 leaks close to 0  (G2)
- E0044 [probe] Path probe: fixed adapter still writes .claude/settings.json; repair enclosed  (G2)
- E0030 [data] MASTER: 10-30-15 with tool lists, settings split, NOCA archives  (G1)
- E0016 [data] Six adopt-only rows need AURORA services; widgets cannot be extended  (G1)
- E0017 [law] Buzz mapping: Groups are stream or forum; AURORA Bridge adds agents  (G1)
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects  (G1)
- E0057 [data] Policy locks and undos now name their source; E0054 mislabels both  (G2)
- E0058 [data] Open adoptions decided: 35 candidates judged, 0 left open  (G2)
- and 10 more, listed in the gates/ canon files
