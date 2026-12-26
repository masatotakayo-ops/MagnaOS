#!/bin/sh
# sh deploy/outage_check.sh [project]: hold a send on each desktop, take Buzz away (stopped for plant,
# frozen for finance), approve while it is away, bring it back, and count the messages on the relay.
# Needs a running stack whose group set-up has had its yes (run deploy/smoke.sh first).
cd "$(dirname "$0")" || exit 1
P=${1:-aurora}
C="docker compose -p $P -f compose.yaml --env-file .env"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env)
PASS=0; FAIL=0
run() { out=$($C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/outage.py "$@" 2>&1)
        printf '%s\n' "$out" | grep -v '^PROBE-END'
        PASS=$((PASS+$(printf '%s\n' "$out" | grep -c '^PASS ')))
        FAIL=$((FAIL+$(printf '%s\n' "$out" | grep -c '^FAIL ')))
        printf '%s\n' "$out" | grep -qx PROBE-END || { FAIL=$((FAIL+1)); echo "FAIL  outage.py $* did not finish"; }; }
# waits for Buzz's own health check; "compose up --wait" gives up at once on a container just unfrozen
back() { $C start buzz >/dev/null 2>&1
         for i in $(seq 60); do
           [ "$(docker inspect -f '{{.State.Health.Status}}' "$($C ps -q buzz)" 2>/dev/null)" = healthy ] && return; sleep 3
         done; FAIL=$((FAIL+1)); echo "FAIL  Buzz did not come back"; }
health() { echo "Docker health while Buzz is $1: slice $(docker inspect -f '{{.State.Health.Status}}' "$($C ps -q slice)")"; }
run arm
$C stop buzz >/dev/null 2>&1; echo "-- buzz stopped"
run down plant
health stopped
back; echo "-- buzz started again"
run up plant
$C pause buzz >/dev/null 2>&1; echo "-- buzz frozen (accepts nothing, closes nothing)"
run down finance
$C unpause buzz >/dev/null 2>&1; echo "-- buzz unfrozen"
back
run up finance
echo "outage: $PASS passed, $FAIL failed"
[ "$FAIL" = 0 ] && [ "$PASS" = 5 ]
