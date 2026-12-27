#!/bin/sh
# sh live.sh screens|smoke [tree] [project]: copy the tree, stack up, check, down -v. One command.
W=$(cd "$(dirname "$0")" && pwd); P=${3:-r24c2}; T=$(mktemp -d); cp -r "${2:-$W/master}" "$T/m"; cd "$T/m"
down() { docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"; }
trap down EXIT
t0=$(date +%s); timeout 300 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
echo "up in $(($(date +%s)-t0)) s"
if [ "$1" = smoke ]; then timeout ${SMOKE_T:-440} sh deploy/smoke.sh $P; rc=$?; else mkdir -p "$W/shots"; ENVFILE="$PWD/deploy/.env" sh "$W/master/deploy/screens_check.sh" $P "$W/shots"; rc=$?; fi
echo "exit $rc"; exit $rc
