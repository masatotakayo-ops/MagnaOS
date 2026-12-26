# Round 15 - gate G3 SLICE

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 3, rejected 0, refuted 2, pruned 0. Active entries: 20.
Validation score: 100 / 100

Accepted:
- E0085 [data] MASTER: all G3 entries merged; worker-request recovery fault closed  (gain 2)
- E0086 [data] MASTER: merged slice, reject recovery repaired, four slots closed  (gain 3)
- E0087 [data] Stand-in class deleted: second worker passes story, injection, kill sweeps  (gain 2)

Refuted or replaced: E0079, E0083

Open questions:
- With the second worker stub swapped in for the whole test suite, 26 tests fail because they read or set the stand-in's own fields. Rewrite those tests so they observe the worker only through the port and the slice's own records, then show the full suite gives the same pass count with either worker, with the counts and the command.
- Typed approvals work through the slice's say function and the server, but nothing shows a person typing the request and both approvals into the mockup's own assistant panel in Chromium and the job reaching Done with no button pressed. Add that browser test in both dark and light, with a control where a bare 'yes' releases nothing.
- The air-gap guard is a Python audit hook in one process, so a child process, a C extension, or a connection opened before the switch can still reach outside. Show a host-level rule (for example a network namespace or nftables set applied by the slice) that refuses a cloud call from a child process the hook cannot see, with the refusal signed in the Ledger and a count of attempts refused.
- The checker matches facts, not meaning: a message that negates or contradicts the source facts still passes and reaches Done. Build a check that catches at least negation, a swapped number, and a wrong supplier name in the drafted message, send such jobs to Replan, and report how many of a planted set it catches against the current checker.

Problems:
- 2 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)
- no submission from: c004, c005, c006

GATE REVIEW DUE: validation score 100 is at or above 80.
