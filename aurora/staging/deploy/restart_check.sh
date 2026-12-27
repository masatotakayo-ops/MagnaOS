#!/bin/sh
# sh deploy/restart_check.sh [project]: hold a job on each desktop, take the WHOLE stack down
# (volumes kept), bring it up, and complete the held jobs. Same command on the Mac and in the cloud.
cd "$(dirname "$0")" || exit 1
P=${1:-aurora}
C="docker compose -p $P -f compose.yaml --env-file .env"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env)
run() { out=$($C exec -T -e PW="$PW" -e ANCHOR="$ANCHOR" slice python deploy/staging/live_check.py "$1" 2>&1);
        printf '%s\n' "$out" | grep -v '^ANCHOR ';
        printf '%s\n' "$out" | grep -qx PROBE-END && ! printf '%s\n' "$out" | grep -q '^FAIL'; }
ANCHOR=
run hold || exit 1
ANCHOR=$(printf '%s\n' "$out" | sed -n 's/^ANCHOR //p')   # held on the host, outside every volume
$C down >/dev/null 2>&1 || exit 1
echo "stack down: $(docker ps -aq --filter "label=com.docker.compose.project=$P" | wc -l | tr -d ' ') containers, volumes kept"
$C up -d --wait --wait-timeout 420 >/dev/null 2>&1 || { $C logs --tail 20; exit 1; }
run finish
