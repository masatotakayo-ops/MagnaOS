# Services in Docker on the Mac

Run on 26 December 2026. Docker 29.10.2, Apple silicon, native images. Result: all three services started and passed their health checks.

| Service | Version | Started | Health check | Result |
|---|---|---|---|---|
| Keycloak | 26.8.4 | Yes | `GET :19000/health/ready` | Status UP |
| LiveKit | 1.14.1 | Yes | `GET :17880/` | 200 |
| Buzz relay | 0.3.0 | Yes | Built in readiness probe | Healthy |
| Buzz: Redis | 7.2.17 | Yes | Built in ping | Healthy |
| Buzz: PostgreSQL | 17.12 | Yes | Built in `pg_isready` | Healthy |
| Buzz: Silo file storage | 2026-09-16 release | Yes | Built in live check | Healthy |

## Checks beyond health
- Keycloak issued an administrator token signed with RS256, and its public key list includes an RS256 key.
- Buzz applied 86 database migrations with 0 failures, and its relay answered with name Buzz Relay, version 0.3.0.
- The Buzz relay log had no warnings, errors, or panics at the time of the check.

## Findings for the cloud session
- **The published Buzz image is behind the pinned commit.** The run tested commit `82f5941`, which has 167 migrations according to `devtank/run1/gates/G1-canon.md`. Image 0.3.0 has 86. The registry has no tag for that commit, so results here do not prove that commit. To match it, build the image from source.
- **Redis needs the override.** Buzz's compose file asks for `redis:7-alpine`. `services/buzz.redis.yml` changes it to `redis:7.2-alpine`.

## Not run
- LiveKit audio and video: only the signalling port was published, so no media call was made.
- Buzz clients, channels, and messages: only startup, health, and migrations were checked.
- Keycloak ran in development mode with its built in database, not a production setup.

## Memory in use when idle
Keycloak 584 MB, Silo 123 MB, PostgreSQL 64 MB, LiveKit 21 MB, Buzz relay 13 MB, and Redis 9 MB.

## Image digests
- `ghcr.io/block/buzz@sha256:84f34c5b801192665b1a05939518d746f25184babf4d6e927d0de7e12e9c5674`
- `redis@sha256:2f66de68111e64c3927859f158f8e666066dae2b97d9f82770a6f37a5aa1c335`
- `quay.io/keycloak/keycloak@sha256:d6fa62cdbf02f731d58ecc23d26dc90d3696a7bd839d6452189ad19b454bb165`
- `livekit/livekit-server@sha256:d5156d09b1053fd51a11d4cb568031185813044ea6a93a19363705fa270b1b3c`

## Steps to repeat
1. Copy `deploy/compose/compose.yml` and `.env.example` from `https://github.com/block/buzz` at commit `82f594193b9c3bd485b5ca884335c0b30203a6c7`. Save the second as `.env`, outside this repository.
2. Replace every `CHANGE_ME` value with a random one, set the addresses to `localhost:13000`, and set `BUZZ_HTTP_PORT=127.0.0.1:13000`.
3. Start Buzz: `docker compose -p aurora-buzz --env-file .env -f compose.yml -f <repository>/devtank/mac/services/buzz.redis.yml up -d --wait`
4. Put `KC_ADMIN_PASSWORD` and `LIVEKIT_SECRET` in a second env file, outside this repository.
5. Start the others: `docker compose --env-file <that file> -f devtank/mac/services/core.yml up -d`

No password is stored in this repository.
