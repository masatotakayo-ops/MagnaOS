# Round 10 - gate G2 CONTRACTS

Roles: EXP 2, MICRO 1, THEO 2, PRED 1
Accepted 4, rejected 2, refuted 2, pruned 0. Active entries: 17.
Validation score: 92 / 100

Accepted:
- E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171  (gain 2)
- E0057 [data] Policy locks and undos now name their source; E0054 mislabels both  (gain 2)
- E0058 [data] Open adoptions decided: 35 candidates judged, 0 left open  (gain 2)
- E0059 [law] Clear approvers and joiners: 10 of 10 leaks close to 0  (gain 2)

Refuted or replaced: E0053, E0051

Open questions:
- In the merged contracts package, 7 of the 15 missing-row plans still say adopting the candidate is open (for example Vexa for integrations), and several rejected candidates are unrelated search hits (a feedback MCP server for desktops, an opencode plugin for events). For each missing row, which relevant candidate was judged, what single fact in its source or licence decides adopt or reject, and does the plan text and its test carry that decision?
- Group records, pending approvals, NOCA bridge state, and Ask undo stacks are all lost when the AURORA service restarts, so a held job or an approval could vanish or be replayed. What durable store and replay rule keeps each of these across a restart, and which test kills the process mid-hold and shows the job is still held, the approval still single use, and the undo still available afterwards?
- The deny-by-default front and the AgentVerse adapter have only been shown against a socket mock and recorded routes; Keycloak claim names come from documentation. Can cloudd and agentd built from the pinned commit be started here, and does the same front refuse a caller with no token, a forged token, and a Viewer write before any request reaches the real service, with the request log saved as evidence?
- Clearance is checked for joiners and approvers, yet job.release does not itself check clearance, NOCA's gate.hold passes no labels, and a group created with no label is recorded as open. Which of these lets a person below a label release work or read content it touches, and what change and failing-first test closes each, with the count of probed leaks before and after?

Problems:
- 6 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)

GATE REVIEW DUE: validation score 92 is at or above 80.
