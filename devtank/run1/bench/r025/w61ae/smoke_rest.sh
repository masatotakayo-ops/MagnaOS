#!/bin/sh
# sh smoke_rest.sh : seeded realm, the part of smoke.sh the 600 s limit cut: two live checks and section 5, down -v.
W=$(cd "$(dirname "$0")" && pwd); P=r25c005r; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"; rm -f deploy/.env
trap 'docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env down -v --remove-orphans >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
timeout 300 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
PW=$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env); A=$(docker ps -q --filter label=com.docker.compose.project=$P --filter label=com.docker.compose.service=slice)
# the same order as smoke.sh: gate, refusal, up, live, and meeting checks leave the state the later checks expect
for f in gate_check.py refusal_check.py up_check.py live_check.py meeting_check.py ask_check.py web_check.py; do
  timeout 100 docker exec -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 $A python deploy/staging/$f; echo "$f exit $?"; done
for f in desktop_check.sh outage_check.sh workspace_check.sh; do timeout 150 sh deploy/$f $P; echo "$f exit $?"; done
