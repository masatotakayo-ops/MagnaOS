#!/bin/sh
# One command: sh run_live.sh [master-tree]  -> starts the staging stack from a COPY of the tree, measures, tears down.
cd "$(dirname "$0")" || exit 1; H=$(pwd); SRC=${1:-$H/../../r022/we0c1/master}; P=r23c002
rm -rf "$H/tree"; cp -r "$SRC" "$H/tree"; D="$H/tree/deploy"
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
trap '$C down -v >/dev/null 2>&1; echo "stack down"; rm -f "$D/.env"' EXIT
timeout 450 sh "$D/up.sh" $P >up.log 2>&1 || { tail -20 up.log; exit 1; }
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$($C ps -q $1)"; }
timeout 560 node measure.js "$(ip slice)" "$(ip keycloak)" "$(sed -n 's/^STAGING_PASSWORD=//p' $D/.env)"
