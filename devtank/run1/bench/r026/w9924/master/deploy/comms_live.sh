#!/bin/sh
# sh deploy/comms_live.sh <project> use|outage : fresh seeded stack, Inbox, Calendar, and Files in Chromium, ends with down -v.
D=$(cd "$(dirname "$0")" && pwd); P=$1; K=${2:-use}
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
[ -f "$D/.env" ] && { echo "deploy/.env exists: use a fresh copy of the tree"; exit 2; }
trap '$C down -v --remove-orphans >/dev/null 2>&1; rm -f "$D/.env"; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"' EXIT
export NODE_PATH=${NODE_PATH:-$(npm root -g)} SHOTS=${SHOTS:-/tmp/commshots-$P}; mkdir -p "$SHOTS"
S=$(date +%s)
timeout 250 sh "$D/up.sh" "$P" > "$SHOTS/up.log" 2>&1 || { tail -20 "$SHOTS/up.log"; $C logs --tail 15 keycloak slice; exit 1; }
echo "## stack up at $(($(date +%s)-S)) s"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' "$D/.env") timeout 280 node "$D/comms_browser.js" "$P" "$K"; R=$?
[ $R = 0 ] || $C logs --tail 15 slice
echo "## done at $(($(date +%s)-S)) s, exit $R"; exit $R
