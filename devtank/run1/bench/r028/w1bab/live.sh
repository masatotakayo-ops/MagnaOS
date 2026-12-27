#!/bin/sh
# sh live.sh <project> [up|walk|all|down] : "all" is one command (about 8 min on a quiet machine). The stages
# "up" (EMPTY stack, /setup checked, wizard run in Chromium) and "walk" (check.js, then down -v) exist for a
# caller with a time limit on a loaded machine.
W=$(cd "$(dirname "$0")" && pwd); P=$1; K=${2:-all}; T=/tmp/claude-0/s/810509977660/scratchpad/$P
if [ $K = up ] || [ $K = all ]; then rm -rf $T; mkdir -p $T; cp -r $W/tree $T/m; rm -rf $W/shots_live; mkdir -p $W/shots_live; fi
D=$T/m/deploy; cd $T/m
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
export MO=moe NODE_PATH=$(npm root -g) SHOTS=$W/shots_live
down() { $C down -v --remove-orphans >/dev/null 2>&1; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"; }
e() { sed -n "s/^$1=//p" $D/.env; }
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice); }
pw() { export CODE=$(e AURORA_SETUP_CODE) PW="pw-$(e STAGING_PASSWORD | cut -c1-20)"; }
up() {
  S=$(date +%s)
  AURORA_REALM=./staging/realm_empty.json timeout 450 sh $D/up.sh $P > $SHOTS/up.log 2>&1 || { tail -20 $SHOTS/up.log; down; exit 1; }
  echo "## up at $(($(date +%s)-S)) s"; pw; IP=$(ip)
  echo "--- /setup on the empty stack, Arabic and English"
  MODE=setup timeout 300 python3 -B $D/forward.py $IP node $W/check.js $SHOTS; echo "setup check exit $?"
  timeout 250 node $D/g5_browser.js $IP setup || { down; exit 1; }
  echo "## wizard done at $(($(date +%s)-S)) s"
}
walk() {
  pw; echo "--- the wizard-built stack, signed in as the owner"
  WHO=omar timeout 500 python3 -B $D/forward.py $(ip) node $W/check.js $SHOTS; echo "walk exit $?"
}
case $K in up) up;; walk) walk; down;; down) down;; all) trap down EXIT; up; walk;; esac
