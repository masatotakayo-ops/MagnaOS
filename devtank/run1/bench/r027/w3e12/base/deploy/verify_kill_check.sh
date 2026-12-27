#!/bin/sh
# sh deploy/verify_kill_check.sh [project]: the slice dies between submit and read-back, Buzz is stopped,
# the slice service starts, Buzz returns. Real containers are stopped and started.
cd "$(dirname "$0")" || exit 1
P=${1:-aurora}
C="docker compose -p $P -f compose.yaml --env-file .env"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env)
F=deploy/staging/verify_kill_check.py
run() { out=$($C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python $F "$@" 2>&1)
        printf '%s\n' "$out" | grep -v -e '^PROBE-END' -e '^RELAY ' -e '^ITEM '
        printf '%s\n' "$out" | grep -qx PROBE-END && ! printf '%s\n' "$out" | grep -q '^FAIL'; }
healthy() { left=180
  until [ "$(docker inspect -f '{{.State.Health.Status}}' "$($C ps -q $1)")" = healthy ]; do
    sleep 2; left=$((left-2)); [ "$left" -gt 0 ] || { echo "FAIL  $1 did not come back"; exit 1; }
  done; }
trap '$C start buzz slice >/dev/null 2>&1' EXIT
healthy slice
run hold || exit 1
item=$(printf '%s\n' "$out" | sed -n 's/^ITEM //p'); n=$(printf '%s\n' "$out" | sed -n 's/^RELAY //p')
$C stop slice >/dev/null 2>&1 || exit 1
out=$($C run --rm --no-deps -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python $F kill "$item" 2>&1); rc=$?
printf '%s\n' "$out" | grep -v '^ Container'
[ "$rc" = 9 ] || { echo "FAIL  the process did not die at the read-back (exit $rc)"; exit 1; }
$C stop buzz >/dev/null 2>&1 || exit 1
echo "buzz stopped"
# docker start, not compose start: compose would start Buzz again as a dependency of the slice
docker start "$($C ps -aq slice | head -n 1)" >/dev/null || exit 1
run down; rc=$?
up=$(docker inspect -f '{{.State.Running}}' "$($C ps -aq buzz)")
if [ "$up" = false ]; then echo "PASS  Buzz stayed stopped through that check"; else echo "FAIL  Buzz is running"; rc=1; fi
$C start buzz >/dev/null 2>&1 || exit 1
healthy buzz; echo "buzz healthy again"
run back "$n" || rc=1
healthy slice
exit $rc
