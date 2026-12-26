# Round 12 - gate G3 SLICE

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 6, rejected 0, refuted 0, pruned 0. Active entries: 11.
Validation score: 71 / 100

Accepted:
- E0067 [data] MASTER: one G3 slice answers L1-L4 and four open slots  (gain 3)
- E0068 [probe] Poisoned email: worker's forward is held, refused, never sent  (gain 2)
- E0069 [data] Story file and typed sentences run two jobs to Done  (gain 2)
- E0070 [data] Air-gapped mode: story reaches Done, cloud call refused and signed  (gain 2)
- E0071 [law] One front gate before every slice endpoint; caller becomes actor  (gain 2)
- E0072 [law] A worker's own request is refuse-only: injected send stays inside  (gain 2)

Open questions:
- The slice refuses to open a ledger folder that holds an earlier run, so a job cannot survive the process dying. Make the slice rebuild every job, its Decide items, and its gate holds from the signed Ledger on start. Then show with a test that killing the process at each state (queued, held at start, running, held at send, verifying) and starting again lands on the same state, without sending twice or asking for an approval twice.
- When the checker fails, the slice job silently goes back to running. Add a test on the full slice where the evidence the checker needs is removed after the worker submits (deleted source file or empty evidence list). Show that the job is never marked Done, that it enters a named Replan state that the Ledger records and the interface shows, and that a later good run can still finish.
- Budgets exist only in the contracts package; the slice never spends or caps anything. Wire a per-job budget into the slice from the story configuration: each worker step and model call spends, budget.warn is raised once at 80 percent and is seen in the Ledger and the mockup, and the job is stopped with a recorded reason when the cap is passed. Give a test with a cap low enough to trip during the story.
- The checker and the status line read the mock worker object directly (core.py reads noca_mock.source and noca_mock.outbound), so the mock cannot be swapped cleanly. Route every worker read through the worker adapter interface, write a conformance test any worker implementation must pass, and pass it with two different stand-ins. Separately, the browser test covers only one theme: run it in both dark and light and report what each checks.

Problems:
- 4 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)
