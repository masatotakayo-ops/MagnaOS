# Round 14 - gate G3 SLICE

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 5, rejected 1, refuted 1, pruned 0. Active entries: 19.
Validation score: 92 / 100

Accepted:
- E0079 [data] MASTER: merged G3 slice, dead-job holds closed, owner default in-scope  (gain 2)
- E0081 [data] L3 passes light and dark, two Scapes, Signature: 6 of 6  (gain 2)
- E0082 [data] Budget stops a job before its first effect, warns at 80  (gain 2)
- E0083 [data] MASTER: one slice, scope-only default, Reject, recovery repaired  (gain 2)
- E0084 [law] Worker port: 12 conformance rules; the checker never asks the worker  (gain 2)

Refuted or replaced: E0074

Open questions:
- The slice's budget warning fires only when spend goes past 80 percent of the limit; a job that reaches exactly 80 percent raises no warning, and the master says it chose this against the slot wording. Settle the threshold with the architecture document and the contract, make the slice and its test agree on one rule that includes the exact 80 percent point, and show the Ledger and the interface carrying the warning at that point, with the change reproducible from one command.
- The checker in aurora_slice/core.py (verify, near line 580) still calls self.noca_mock.source(), and the slice builds MockNoca and calls keep, hands, code, and outbound on it directly; the conformance test swaps only the transport, so the stand-in is still present. Remove every reach-in so the slice touches a worker only through the adapter, then run the full story, the kill sweep, and the injection test with the stand-in deleted and a second worker plugged in, hashing core.py in both runs.
- The double kill and restart sweep is run only with the stand-in worker; restart was never run with the second worker shape. Run the per-ledger-line kill sweep and the double kill with the ticket-queue worker behind the adapter, and report how many kill points end the same as an unbroken run, with no repeated send and no question asked twice.
- The Work Ledger still cannot tell a ledger rolled back to an older signed head from the real one, and a stolen signing key lets anyone write a valid history. Propose and test a remedy kept outside the slice's folder (for example a witnessed head counter or a second key held by the gate) and measure how many rollback points across a full story are refused.

Problems:
- 6 genome lines dropped as unearned (they named no accepted entry of that cell or its line of work)

GATE REVIEW DUE: validation score 92 is at or above 80.
