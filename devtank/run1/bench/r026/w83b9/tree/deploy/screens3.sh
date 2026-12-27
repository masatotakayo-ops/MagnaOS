#!/bin/sh
# sh deploy/screens3.sh <project> [shot folder]: Inbox, Calendar, and Files on a fresh stack, ends with down -v.
D=$(cd "$(dirname "$0")" && pwd); P=$1; SHOTS=${2:-/tmp/screens3-$1}; mkdir -p "$SHOTS"
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
[ -f "$D/.env" ] && { echo "deploy/.env exists: use a fresh copy of the tree"; exit 2; }
trap '$C down -v --remove-orphans >/dev/null 2>&1; rm -f "$D/.env"; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l)"' EXIT
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
S=$(date +%s); at() { echo "## $1 at $(($(date +%s)-S)) s"; }
timeout 300 sh "$D/up.sh" "$P" > "$SHOTS/up.log" 2>&1 || { tail -20 "$SHOTS/up.log"; exit 1; }
at "stack up"
# the Files stand-in: one project with a file, a hidden file, and a dangling link
$C exec -T slice sh -c 'mkdir -p /data/plant/files/line3 && cd /data/plant/files/line3 && echo a,b > a.csv && echo secret > .env && ln -s /nowhere/x dangling'
timeout 200 python3 -B "$D/join_live.py" "$P" | grep -E "^(FAIL|join_live)"; at "real LiveKit joins made"
PROJECT=$P CHECK_JS=screens3_check.js timeout 280 python3 -B "$D/screens_check.py" "$P" "$SHOTS"; R=$?; at "screens checked"
echo "screens3: exit $R"; exit $R
