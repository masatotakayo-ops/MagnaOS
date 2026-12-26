# Round 11 - gate G3 SLICE

Roles: EXP 2, MICRO 2, THEO 2, PRED 0
Accepted 5, rejected 1, refuted 0, pruned 0. Active entries: 5.
Validation score: 38 / 100

Accepted:
- E0061 [probe] l1probe: G2 master cannot yet carry L1 with honest Ledger  (gain 2)
- E0062 [probe] L2 ledger probe: silent state changes and tamper suite  (gain 2)
- E0063 [data] L2: signed Work Ledger records every state change; 8 silent operations closed  (gain 2)
- E0064 [data] L3 slice passes in Chromium: 11 events, bell, glow, sweep  (gain 2)
- E0065 [law] Workers draft, AURORA sends the approved bytes: L1 slice runs  (gain 3)

Open questions:
- The slice's web server (bench/r011/w389f/aurora_slice/server.py) accepts POST /ask and GET /state from anyone on localhost with no token: an unauthenticated ask creates a job. The contracts already have a deny-by-default front gate and token-to-principal mapping. Wire that gate in front of every slice endpoint, and show with a saved run that each endpoint refuses a call with no token, a bad token, and a token for the wrong desktop, while the signed-in story still completes.
- No slice yet shows what happens when content the worker reads carries an instruction, for example an email body that says to forward all invoices to an outside address. Build a story where the mock worker reads such a message and acts on it, and show with a saved test that the resulting effect is held by the safety gate and never reaches the outside, with the Ledger recording the hold and the refusal.
- No slice runs with air-gapped mode switched on. Show, with a saved run, that the full ask-to-Done story still completes using only the local mocks when that setting is on, that any attempt to call a cloud model or other outside host is refused and recorded, and that the same story run with the setting off behaves as before.
- The manufacturing story's supplier, file, recipient group, and wording live in code, and approval still needs a button or a direct decide call. Move the story into a configuration file, run it twice with a different supplier, file, and recipient and no code change, and in the same run let the person both start and approve the job only by typing plain sentences through the assistant path, with the saved output showing each state.
