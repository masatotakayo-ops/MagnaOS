#!/bin/sh
# sh smoke_run.sh : seeded realm (as before), the master's own smoke.sh, down -v.
W=$(cd "$(dirname "$0")" && pwd); P=r25c005s; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"; rm -f deploy/.env
trap 'docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env down -v --remove-orphans >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
timeout 300 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
timeout 470 sh deploy/smoke.sh $P; echo "smoke exit $?"
