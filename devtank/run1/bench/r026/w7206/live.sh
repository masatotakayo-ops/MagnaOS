#!/bin/sh
# sh live.sh <tree> <project> <script.js>: seeded stack up, one Chromium script, down -v. One command.
W=$(cd "$(dirname "$0")" && pwd); D=$(cd "$1/deploy" && pwd); P=$2
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
[ -f "$D/.env" ] && { echo "$D/.env exists: use a fresh copy of the tree"; exit 2; }
end(){ $C down -v --remove-orphans >/dev/null 2>&1; rm -f "$D/.env"; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"; }
trap end EXIT; trap 'exit 143' INT TERM
S=$(date +%s)
timeout 420 sh "$D/up.sh" "$P" >/tmp/$P.up.log 2>&1 || { tail -20 /tmp/$P.up.log; $C logs --tail 15 keycloak slice; exit 1; }
echo "## stack up after $(($(date +%s)-S)) s"
export NODE_PATH=${NODE_PATH:-$(npm root -g)} PROJECT=$P DEPLOY=$D PW=$(sed -n 's/^STAGING_PASSWORD=//p' "$D/.env")
timeout ${NT:-200} node "$W/$3"; R=$?
echo "## done after $(($(date +%s)-S)) s, exit $R"
