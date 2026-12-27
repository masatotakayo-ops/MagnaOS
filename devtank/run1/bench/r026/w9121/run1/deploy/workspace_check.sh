#!/bin/sh
# sh deploy/workspace_check.sh [project]: one workspace setting holder, one query across desktops, and a
# desktop ledger put back older or deleted is refused. The slice is stopped twice; the ledgers are restored.
cd "$(dirname "$0")" || exit 1
P=${1:-aurora}
C="docker compose -p $P -f compose.yaml --env-file .env"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env)
FAILED=0
run() { out=$($C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/workspace_check.py "$1" 2>&1)
        printf '%s\n' "$out" | grep -v '^PROBE-END'
        printf '%s\n' "$out" | grep -q '^FAIL' && FAILED=1
        printf '%s\n' "$out" | grep -qx PROBE-END; }
vol() { $C run --rm --no-deps -T slice sh -ec "$1" >/dev/null 2>&1; }
door() { left=120; until $C exec -T slice python -c 'import urllib.request as u,sys
try: u.urlopen("http://127.0.0.1:8765/state", timeout=4)
except Exception as e: sys.exit(0 if getattr(e,"code",0)==401 else 1)
sys.exit(1)' >/dev/null 2>&1; do sleep 2; left=$((left-2)); [ "$left" -gt 0 ] || { echo "FAIL  the slice did not come back"; exit 1; }; done; }
swap() { $C stop slice >/dev/null 2>&1 && vol "$1" && $C start slice >/dev/null 2>&1 || { echo "FAIL  could not swap a ledger"; exit 1; }; door; }
run holder || exit 1
run prepare || exit 1
swap 'mv /data/finance /data/_new && cp -a /data/_old /data/finance'
run rolled || exit 1
swap 'rm -rf /data/finance'
run gone || exit 1
swap 'rm -rf /data/finance /data/_old && mv /data/_new /data/finance'
run whole || exit 1
exit $FAILED
