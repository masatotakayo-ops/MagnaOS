#!/bin/sh
# sh regress.sh [project]: the SEEDED staging stack on the merged tree; the base's own screens and Ask checks; down -v.
W=$(cd "$(dirname "$0")" && pwd); P=${1:-r25c003s}; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"; rm -f deploy/.env
trap 'docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
timeout 400 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
mkdir -p "$W/shots"; R=0
timeout 290 python3 -B deploy/screens_check.py $P "$W/shots" || R=1; echo "screens exit $R"
timeout 200 python3 -B deploy/ask_browser.py $P; A=$?; echo "ask exit $A"; [ $R -eq 0 ] && [ $A -eq 0 ]
