#!/bin/sh
# sh live.sh browser|smoke|workspace|plants : copy of master, stack up, check, down -v. One command.
W=$(cd "$(dirname "$0")" && pwd); P=r23c3; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"
trap 'docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
timeout 450 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
if [ "$1" = smoke ]; then timeout 400 sh deploy/smoke.sh $P; exit $?; fi
if [ "$1" = workspace ]; then timeout 400 sh deploy/workspace_check.sh $P; exit $?; fi
if [ "$1" = plants ]; then timeout 420 python3 -B "$W/live_plants.py" $P; exit $?; fi
IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $(docker ps -q --filter label=com.docker.compose.project=$P --filter label=com.docker.compose.service=slice))
PW=$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)
NODE_PATH=${NODE_PATH:-/usr/local/lib/node_modules_global} timeout 150 node "$W/browser.js" $IP "$PW"
