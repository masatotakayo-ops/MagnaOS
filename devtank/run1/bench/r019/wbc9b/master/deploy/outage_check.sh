#!/bin/sh
# sh deploy/outage_check.sh [project]: on the RUNNING stack, stop and start the Buzz container around a
# held send. Same command on the Mac and in the cloud; the host needs only sh and docker.
cd "$(dirname "$0")" || exit 1
P=${1:-aurora}
C="docker compose -p $P -f compose.yaml --env-file .env"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env)
PASS=0; FAIL=0; CTX=
run() { out=$($C exec -T -e PW="$PW" -e CTX="$CTX" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/outage_check.py "$1" 2>&1)
        printf '%s\n' "$out" | grep -v '^CTX '
        n=$(printf '%s\n' "$out" | sed -n 's/^CTX //p'); [ -n "$n" ] && CTX=$n
        PASS=$((PASS+$(printf '%s\n' "$out" | grep -c '^PASS ')))
        FAIL=$((FAIL+$(printf '%s\n' "$out" | grep -c '^FAIL ')))
        printf '%s\n' "$out" | grep -qx PROBE-END || { FAIL=$((FAIL+1)); echo "FAIL  $1 did not finish"; }; }
stop()  { $C stop buzz >/dev/null 2>&1; echo "-- buzz stopped"; }
back()  { $C up -d --wait --wait-timeout 200 buzz >/dev/null 2>&1; echo "-- buzz $($C ps --format '{{.Health}}' buzz)"; }
echo "== round 1: stopped while held, approved during the outage"
run hold; stop; run during; back; run after
echo "== round 2: same, and the slice restarts while Buzz is stopped"
CTX=; run hold; stop; run during
$C restart slice >/dev/null 2>&1; echo "-- slice restarted"; sleep 8; echo "-- slice $($C ps -a --format '{{.State}}' slice)"
run still; back; $C up -d --wait --wait-timeout 200 slice >/dev/null 2>&1; run after
echo "== lost replies (fault injected in the client, real relay)"
run lost
echo "outage: $PASS passed, $FAIL failed"
[ "$FAIL" = 0 ] && [ "$PASS" -gt 0 ]
