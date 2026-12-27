#!/bin/sh
# sh live.sh <project> <view> [tree]: seeded staging stack up, walk all windows (en, ar) at one size plus toasts, down -v.
H=$(cd "$(dirname "$0")" && pwd); P=$1; V=$2; T=$(mktemp -d); cp -r "$H/${3:-tree}" $T/m; D=$T/m/deploy; export NODE_PATH=$(npm root -g)
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"; S=$(date +%s)
down() { $C down -v --remove-orphans >/dev/null 2>&1; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"; }
trap down EXIT
timeout ${UT:-300} sh $D/up.sh $P > $H/up_$V.log 2>&1 || { tail -15 $H/up_$V.log; exit 1; }
echo "stack up at $(($(date +%s)-S)) s"
IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice))
export PW=$(sed -n 's/^STAGING_PASSWORD=//p' $D/.env)
[ -n "$NOTOAST" ] || timeout 100 python3 -B $D/forward.py $IP node $H/toast.js
echo "toasts done at $(($(date +%s)-S)) s"
timeout ${WT:-330} python3 -B $D/forward.py $IP node $H/walk.js $H/live_$V.json all $V
python3 $H/sum.py $H/live_$V.json | cut -c1-200
echo "walk done at $(($(date +%s)-S)) s"
