#!/bin/sh
# sh run.sh <project> [all|up|walk|base|plants|down] : ONE stack on a copy, empty realm, workspace made over POST /setup.
# all (default) = up, walk tree/ at 360 and 1280, the same walk on the unchanged E0142 screens (base/), 4 planted breaks,
# down -v. The stages exist for callers with a time limit (the stack stays up between them; end with "down"). V=360 walks one width.
H=$(cd "$(dirname "$0")" && pwd); P=${1:-r28c2}; K=${2:-all}
T="$H/stack_$P"; D="$T/app/deploy"; mkdir -p "$H/shots"
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
S=$(date +%s); R=0
down() { $C down -v --remove-orphans >/dev/null 2>&1; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"; rm -rf "$T"; }
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice); }
again() { $C restart slice >/dev/null 2>&1; timeout 200 $C up -d --wait slice >/dev/null 2>&1; }
env_() { export CODE=$(sed -n 's/^AURORA_SETUP_CODE=//p' "$D/.env") PW="pw-$(sed -n 's/^STAGING_PASSWORD=//p' "$D/.env" | cut -c1-20)"; }
walk() { env_; timeout ${LIMIT:-560} node "$H/walk.js" $(ip) walk; }
put() { rm -rf "$D/../aurora_slice"; cp -r "$H/$1/aurora_slice" "$D/../aurora_slice"; }
up() {
  mkdir -p "$T"; [ -d "$T/app" ] || cp -r "$H/tree" "$T/app"
  sed -i "s/retries: 72/retries: 100/" "$D/compose.yaml"; sed -i "s/--wait-timeout 420/--wait-timeout 560/" "$D/up.sh"   # this copy only: a loaded 4-core bench
  AURORA_REALM=./staging/realm_empty.json timeout 575 sh "$D/up.sh" "$P" > "$T/up.log" 2>&1 || { tail -5 "$T/up.log"; down; exit 1; }
  echo "## stack up in $(($(date +%s)-S)) s"; env_
  timeout 120 node "$H/walk.js" $(ip) setup || { down; exit 1; }
}
tree() { echo "=== tree"; put tree; again; SHOTS="$H/shots" walk || R=1; }
base() { echo "=== base: the unchanged E0142 slice on the same stack and data"; put base; again; walk; echo "base walk exit $?"; }
plant() { # name, file, sed expression
  put tree; sed -i "$3" "$D/../aurora_slice/$2"
  cmp -s "$D/../aurora_slice/$2" "$H/tree/aurora_slice/$2" && { echo "FAIL  plant changed nothing: $1"; R=1; return; }
  again; V=360 LIMIT=400 walk > "$T/plant.log" 2>&1 && { echo "FAIL  plant stayed green: $1"; R=1; } || echo "PASS  plant red: $1: $(grep -c '^FAIL' "$T/plant.log") FAIL, first: $(grep -m1 '^FAIL' "$T/plant.log" | cut -c1-260)"; }
plants() {
  case ${N:-1234} in *1*) plant "role option has no value" admin_screen.js 's/<option value="${r}">/<option>/';; esac
  case ${N:-1234} in *2*) plant "one word not listed" arabic_admin.js "s/'Set budget':'[^']*',//";; esac
  case ${N:-1234} in *3*) plant "name not marked as data" admin_screen.js 's/<b data-user style="font-weight:600;min-width:120px">${esc(u.name)}/<b style="font-weight:600;min-width:120px">${esc(u.name)}/';; esac
  case ${N:-1234} in *4*) plant "no phone rule for Settings tiles" arabic_admin.js 's/{grid-template-columns:minmax(0,1fr)}/{}/';; esac
}
case $K in
  all) trap down EXIT; up; tree; base; plants;;
  up) up;;
  walk) tree;;
  base) base;;
  plants) plants;;
  down) down;;
esac
echo "run.sh $K: exit $R after $(($(date +%s)-S)) s"; exit $R
