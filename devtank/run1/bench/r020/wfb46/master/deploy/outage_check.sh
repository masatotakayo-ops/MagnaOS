#!/bin/sh
# sh deploy/outage_check.sh [project]: stop the real Buzz under a held send, approve, start it, approve.
cd "$(dirname "$0")" || exit 1
P=${1:-aurora}
C="docker compose -p $P -f compose.yaml --env-file .env"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env)
run() { out=$($C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/outage_check.py "$@" 2>&1)
        printf '%s\n' "$out" | grep -v -e '^PROBE-END' -e '^RELAY '
        printf '%s\n' "$out" | grep -qx PROBE-END && ! printf '%s\n' "$out" | grep -q '^FAIL'; }
trap '$C start buzz >/dev/null 2>&1' EXIT
run hold || exit 1
n=$(printf '%s\n' "$out" | sed -n 's/^RELAY //p')
$C stop buzz >/dev/null 2>&1 || exit 1
echo "buzz stopped"
run down; rc=$?
$C restart slice >/dev/null 2>&1 || exit 1
left=180
until $C exec -T slice python -c 'import urllib.request,urllib.error,sys
try: urllib.request.urlopen("http://127.0.0.1:8765/state", timeout=4)
except urllib.error.HTTPError as e: sys.exit(e.code != 401)
sys.exit(1)' >/dev/null 2>&1; do
  sleep 2; left=$((left-2)); [ "$left" -gt 0 ] || { echo "FAIL  the slice did not start while Buzz was stopped"; exit 1; }
done
echo "slice restarted while buzz is stopped"
run down || rc=1
$C start buzz >/dev/null 2>&1 || exit 1
left=180
until [ "$(docker inspect -f '{{.State.Health.Status}}' "$($C ps -q buzz)")" = healthy ]; do
  sleep 2; left=$((left-2)); [ "$left" -gt 0 ] || { echo "FAIL  buzz did not come back"; exit 1; }
done
echo "buzz healthy again"
run back "$n" || exit 1
exit $rc
