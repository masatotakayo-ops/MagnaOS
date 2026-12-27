Real here: PostgreSQL 17, Redis 7.2, Buzz from commit 82f5941, Keycloak 26.8.4, LiveKit 1.14.1, contracts, slice.
The slice service runs one engine and one signed Ledger per desktop (plant, finance), posts to the real
relay, mints LiveKit join tokens for agents, and asks the model service on request.
Still stand-ins: see ../STANDINS.md. No file store: Buzz media and git hosting do not work. Keycloak runs in
development mode and makes new keys on restart (bring the whole stack down and up, as restart_check.sh
does). No host port is published.
Commands:  sh deploy/up.sh NAME ; sh deploy/smoke.sh NAME ; sh deploy/restart_check.sh NAME
On the Mac: AURORA_MODEL=<a name from: ollama list> sh deploy/up.sh NAME
