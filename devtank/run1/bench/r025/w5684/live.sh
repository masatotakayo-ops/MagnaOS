#!/bin/sh
# sh live.sh arabic screens ... : copy of master, stack up, the checks named, down -v. One command.
W=$(cd "$(dirname "$0")" && pwd); P=r25c6; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"; rm -f deploy/.env
trap 'docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
timeout 400 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
for c in "$@"; do
  case $c in
    arabic) IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $(docker ps -q --filter label=com.docker.compose.project=$P --filter label=com.docker.compose.service=slice))
      mkdir -p "$W/live_shots"; PW="$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)" QUICK=1 NODE_PATH=$(npm root -g) timeout 250 python3 -B "$W/forward.py" $IP node "$W/arabic_check.js" "$W/live_shots";;
    screens) timeout 250 python3 -B deploy/screens_check.py $P;;
    smoke) timeout 300 sh deploy/smoke.sh $P;;
  esac
  echo "exit $c $?"
done
