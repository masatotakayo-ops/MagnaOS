#!/bin/sh
# sh run.sh outage|screens <project> : works on a throw-away copy of master/
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); cp -r "$H/master" "$T/a"
if [ "$1" = outage ]; then export SHOTS=$H/shots; exec sh "$T/a/deploy/outage_live.sh" "$2" "$H/bridge.base.js"
else
  C="docker compose -p $2 -f $T/a/deploy/compose.yaml --env-file $T/a/deploy/.env"
  trap '$C down -v --remove-orphans >/dev/null 2>&1; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$2 | wc -l)"' EXIT
  P=$2; timeout 300 sh "$T/a/deploy/up.sh" "$P" >/dev/null 2>&1 || exit 1
  export NODE_PATH=$(npm root -g); timeout 290 python3 -B "$T/a/deploy/screens_check.py" "$P" "$H/shots"
fi
