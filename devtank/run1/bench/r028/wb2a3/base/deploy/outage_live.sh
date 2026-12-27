#!/bin/sh
# sh deploy/outage_live.sh <project> [older bridge.js] : seeded stack, outage checks, ends with down -v.
D=$(cd "$(dirname "$0")" && pwd); P=$1
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
[ -f "$D/.env" ] && { echo "deploy/.env exists: use a fresh copy of the tree"; exit 2; }
trap 'exit 124' INT TERM
trap '$C unpause slice >/dev/null 2>&1; $C down -v --remove-orphans >/dev/null 2>&1; rm -f "$D/.env"; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"' EXIT
export NODE_PATH=${NODE_PATH:-$(npm root -g)} SHOTS=${SHOTS:-/tmp/outage-$P}; mkdir -p "$SHOTS"
S=$(date +%s)
timeout 420 sh "$D/up.sh" "$P" > "$SHOTS/up.log" 2>&1 || { tail -20 "$SHOTS/up.log"; $C logs --tail 15 keycloak slice; exit 1; }
echo "## stack up in $(($(date +%s)-S)) s"
export PROJECT=$P ENVFILE="$D/.env" PW=$(sed -n 's/^STAGING_PASSWORD=//p' "$D/.env") BASE_BRIDGE=$2
timeout 420 node "$D/outage_browser.js" $(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice)); R=$?
echo "outage_live: exit $R"; exit $R
