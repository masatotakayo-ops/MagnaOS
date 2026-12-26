# Round 16 - gate G4 DESIGN

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 4, rejected 2, refuted 0, pruned 0. Active entries: 4.
Validation score: 44 / 100

Accepted:
- E0088 [probe] Stand-in register and probe: 12 stand-ins, 3 gaps, jail fails  (gain 2)
- E0091 [data] L3: one smoke command, 15 pass, 7 of 7 faults caught  (gain 2)
- E0092 [law] Staging health checks test what the next service needs, not liveness  (gain 3)
- E0093 [law] A design holds only if the architecture and code confirm it  (gain 2)

Open questions:
- The staging slice still talks to an in-memory Buzz. With the real Buzz 82f5941 container on the compose network, create an AURORA group that has an agent as a member, post a message into it through the slice's Buzz adapter, and read the same message back from the relay. Remember Buzz's group type refuses agents and direct messages cap at 9 members, so say which Buzz object you used and why. Save the command and its output, and add it to deploy/smoke.sh.
- No run yet shows two jobs at once. Start two jobs from two different users on two different desktops (for example Plant and Finance) against the staging stack at the same time, and show with saved output that neither job, its Ledger entries, nor its Decide items are visible to the other user, and that each held approval can be given only by a user whose Keycloak role covers that desktop, while the other user is refused.
- The restart check only shows one job record surviving a slice restart. Bring the whole compose stack down without removing volumes and back up, then show that jobs, open Decide items, and the signed Ledger chain all survive with the chain still verifying, and that a job held for approval before the restart completes once it is approved after. Save before and after counts for each.
- LiveKit is checked for room create, list, and delete, but no agent joins. Issue a participant token for an agent identity from the slice or its LiveKit adapter, have it accepted by the running livekit-server v1.14.1 (a real join or a server-side validation call), and show a wrongly signed agent token refused. Also confirm the budget follow-up end to end on staging: a job over its desktop budget stops before its first effect, Decide shows the reason, and raising the budget lets it continue.
