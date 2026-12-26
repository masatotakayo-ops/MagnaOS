Real here: PostgreSQL 17, Redis 7.2, Buzz from commit 82f5941, Keycloak 26.8.4, LiveKit 1.14.1, contracts, slice.
Not wired yet: the slice still posts to its in-memory Buzz and writes its text from a template; it does
not call the Buzz relay, LiveKit, or the model service. No file store: Buzz media and git hosting do
not work. Keycloak runs in development mode and forgets its data on restart (new keys: restart
contracts and slice). No host port is published.
