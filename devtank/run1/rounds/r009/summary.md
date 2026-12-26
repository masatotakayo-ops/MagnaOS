# Round 9 - gate G2 CONTRACTS

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 6, rejected 0, refuted 1, pruned 0. Active entries: 15.
Validation score: 100 / 100

Accepted:
- E0049 [probe] Spec Kit analyze: 372 contradictions in E0047, fixed master gives 0  (gain 2)
- E0050 [data] MASTER: NOCA worker reports back; approval now actually resumes it  (gain 2)
- E0051 [data] MASTER: NOCA approvals become Decide items; real worker resumes  (gain 2)
- E0052 [data] MASTER: role, agent, and group rules; 8 of 9 leaks closed  (gain 2)
- E0053 [law] MASTER: labels come from the workspace; previous permission holes 9/9 closed  (gain 2)
- E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping  (gain 2)

Refuted or replaced: E0047

Open questions:
- The current contracts master records a setting change without saying where it came from (the settings app, a request in words, a policy, or an undo). History tuples hold key, place, old, and new only. Add a source to every recorded change and to setting.changed, carry in the request-in-words path that turns 'turn on quiet hours at 10 pm' into an admitted change list, and write a test that fails when the source is dropped or wrong.
- In the current master the safety gate lets a person approve an action without checking that person's clearance for the data the action touches, and adding a member to a group never checks the joiner's clearance. Close both: an approver below the action's label is refused, and a member add into a restricted or confidential group is refused unless the joiner is cleared, with tests for people and agents that reach a socket mock zero times.
- The NOCA adapter in the current master cannot resume a worker after a person approves, because NOCA's respond only records the answer. Merge a working approve, deny, and resume path into the master so a held worker becomes a Decide item, runs nothing until decided, resumes, and stops at verifying, and so paused or interrupted workers map to job states. Show tests that fail on the old adapter.
- Several missing-row plans reject or leave open a partial-fit candidate while other permissive search results were never read (for example six for the Teams, Zoom, and Webex connectors, five for calendar). For the rows with unread results, read the best two candidates in the clones, record licence and what each delivers with file and line evidence, and turn every 'adopting that part is still open' into a decision with a reason.
