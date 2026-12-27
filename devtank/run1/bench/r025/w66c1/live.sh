#!/bin/sh
# sh live.sh wizard : empty stack, wizard, three sign-ins, Settings change, outage, full down and up, checks, down -v.
# sh live.sh screens|browser_ask|smoke : seeded stack, the master's own check, down -v.
W=$(cd "$(dirname "$0")" && pwd); P=r25c004; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"; rm -f deploy/.env; mkdir -p "$W/out"
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
trap '$C down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers, $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l) volumes"' EXIT
trap 'exit 143' TERM INT
export NODE_PATH=${NODE_PATH:-$(npm root -g)}; S=$(date +%s)
[ "$1" = wizard ] && export AURORA_REALM=./staging/realm_empty.json
timeout 300 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; $C logs --tail 15 slice keycloak; exit 1; }
echo "stack up in $(($(date +%s)-S)) s"
env_of() { sed -n "s/^$1=//p" deploy/.env; }
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice); }
state() { $C exec -T -e PYTHONDONTWRITEBYTECODE=1 slice python - "$(env_of KC_ADMIN_PASSWORD)" < "$W/state.py"; }
case $1 in
 wizard)
  export CODE=$(env_of AURORA_SETUP_CODE) PW="pw-$(env_of STAGING_PASSWORD | cut -c1-20)" SHOTS="$W/out"; R=0
  echo "=== state BEFORE"; state
  echo "=== wizard"; timeout 150 node "$W/wizard.js" $(ip) setup || R=1
  echo "=== settings change"; timeout 120 node "$W/flow.js" $(ip) change || R=1
  echo "=== model service stopped"; $C stop model >/dev/null 2>&1
  timeout 60 node "$W/flow.js" $(ip) outage || R=1
  st=$(docker inspect -f '{{.State.Status}}' $($C ps -aq model)); echo "model container after the checks: $st"; [ "$st" = exited ] || R=1
  $C start model >/dev/null 2>&1
  echo "=== full down (volumes kept) and up"; a=$(docker inspect -f '{{.Id}}' $($C ps -q slice))
  $C down >/dev/null 2>&1; echo "containers after down: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l)"
  timeout 300 sh deploy/up.sh $P > "$T/up2.log" 2>&1 || { tail -20 "$T/up2.log"; exit 1; }
  [ "$a" != "$(docker inspect -f '{{.Id}}' $($C ps -q slice))" ] && echo "new slice container"
  timeout 120 node "$W/flow.js" $(ip) after || R=1
  echo "=== state AFTER"; state
  $C exec -T slice python deploy/staging/slice_service.py health >/dev/null 2>&1 && echo "PASS  health: every ledger verifies" || { echo "FAIL  health"; R=1; }
  echo "wizard flow exit $R, $(($(date +%s)-S)) s";;
 rest) PW=$(env_of STAGING_PASSWORD)   # the part of smoke.sh a time limit cut: its remaining checks, same scripts
  for f in ask_check.py web_check.py; do timeout 120 $C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/$f; echo "exit $f $?"; done
  for f in desktop_check.sh outage_check.sh workspace_check.sh; do timeout 150 sh deploy/$f $P; echo "exit $f $?"; done;;
 workspace) timeout 380 sh deploy/workspace_check.sh $P; echo "exit $?";;
 screens) timeout 290 python3 -B deploy/screens_check.py $P "$W/out"; echo "exit $?";;
 browser_ask) timeout 200 python3 -B deploy/ask_browser.py $P; echo "exit $?";;
 smoke) timeout 370 sh deploy/smoke.sh $P; echo "exit $?";;
esac
