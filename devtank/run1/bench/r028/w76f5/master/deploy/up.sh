#!/bin/sh
# sh deploy/up.sh [project]: make deploy/.env once, start the stack, wait until every service is healthy.
set -e
cd "$(dirname "$0")"
rnd() { od -An -N32 -tx1 /dev/urandom | tr -d ' \n'; }
if [ ! -f .env ]; then
  ( umask 077
    for n in DB_PASSWORD REDIS_PASSWORD BUZZ_RELAY_KEY BUZZ_HOOK_SECRET KC_ADMIN_PASSWORD STAGING_PASSWORD LIVEKIT_SECRET AURORA_BUZZ_SEED AURORA_SETUP_CODE AURORA_SETUP_SECRET; do
      echo "$n=$(rnd)"
    done > .env
    echo "AURORA_SECOND_PERSON=${AURORA_SECOND_PERSON:-off}" >> .env
    # An empty server with the setup wizard: AURORA_REALM=./staging/realm_empty.json sh deploy/up.sh
    if [ -n "${AURORA_REALM:-}" ]; then echo "AURORA_REALM=$AURORA_REALM" >> .env; fi
    if [ "$(uname)" = Darwin ]; then
      printf 'AURORA_MODEL_UPSTREAM=http://host.docker.internal:11434\nAURORA_INSIDE=model,contracts,slice,buzz,keycloak,livekit,postgres,redis,host.docker.internal\nAURORA_MODEL=%s\n' "${AURORA_MODEL:?on the Mac set AURORA_MODEL to a name from: ollama list}" >> .env
    fi ) || { rm -f .env; exit 1; }
fi
docker compose -p "${1:-aurora}" -f compose.yaml --env-file .env up -d --wait --wait-timeout 420
docker compose -p "${1:-aurora}" -f compose.yaml --env-file .env ps --format '{{.Service}} {{.Image}} {{.Health}}'
