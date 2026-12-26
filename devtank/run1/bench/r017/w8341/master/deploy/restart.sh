#!/bin/sh
# sh deploy/restart.sh <project>: on a freshly started stack, make work, take the whole stack down
# WITHOUT removing volumes, start it again, and check the restart contract. Host needs sh and docker.
set -e
cd "$(dirname "$0")"
P="${1:?usage: sh deploy/restart.sh <project>}"
C="docker compose -p $P -f compose.yaml --env-file .env"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env)
A=$(umask 077; mktemp)
trap 'rm -f "$A"' EXIT
$C exec -T -e PW="$PW" slice python deploy/staging/restart_check.py before > "$A"
$C down
echo "DOWN containers left: $($C ps -aq | wc -l), volumes kept: $(docker volume ls -q --filter label=com.docker.compose.project="$P" | tr '\n' ' ')"
$C up -d --wait --wait-timeout 420
$C exec -T -e PW="$PW" slice python deploy/staging/restart_check.py after < "$A"
