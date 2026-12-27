#!/bin/sh
# sh run.sh screens, ask, browser, smoke, workspace, restart : copy of master, stack up, one check, down -v. One command.
W=$(cd "$(dirname "$0")" && pwd); P=r24c1; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"; rm -f deploy/.env
trap 'docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
timeout 450 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
mkdir -p "$W/shots"
for c in "$@"; do
  case $c in
    screens) timeout 290 python3 -B deploy/screens_check.py $P "$W/shots";;
    ask) timeout 200 python3 -B deploy/ask_browser.py $P;;
    smoke) timeout 400 sh deploy/smoke.sh $P;;
    workspace) timeout 300 sh deploy/workspace_check.sh $P;;
    restart) timeout 200 docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env exec -T -e PYTHONDONTWRITEBYTECODE=1 -e PW="$(sed -n "s/^STAGING_PASSWORD=//p" deploy/.env)" slice python deploy/staging/gate_check.py; timeout 300 sh deploy/restart_check.sh $P;;
    kill) timeout 250 sh deploy/verify_kill_check.sh $P;;
    browser) IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $(docker ps -q --filter label=com.docker.compose.project=$P --filter label=com.docker.compose.service=slice))
      NODE_PATH=$(npm root -g) timeout 150 node "$W/browser.js" $IP "$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)";;
  esac
  echo "exit $c $?"
done
