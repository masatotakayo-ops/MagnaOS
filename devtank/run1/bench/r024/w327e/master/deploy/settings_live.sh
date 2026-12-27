#!/bin/sh
# sh deploy/settings_live.sh main|faults [project] [outdir]: copy of this tree, stack up, checks, down and up, a model
# outage, one planted break, down -v. Host needs docker, node, and Playwright.
PHASE=$1; SRC=$(cd "$(dirname "$0")/.." && pwd); P=${2:-aurora-settings}; OUT=${3:-/tmp}; T=$(mktemp -d); cp -r "$SRC" "$T/m"; cd "$T/m/deploy" || exit 1
C="docker compose -p $P -f compose.yaml --env-file .env"
trap '$C down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers, $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l) volumes"' EXIT
trap 'exit 1' INT TERM
FAILED=0
up() { timeout 450 sh up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }; echo "stack up $(date +%T)"; PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env); }
run() { out=$($C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/settings_check.py "$@" 2>&1)
        printf '%s\n' "$out" | grep -v '^PROBE-END'
        printf '%s\n' "$out" | grep -q '^FAIL' && FAILED=1
        printf '%s\n' "$out" | grep -qx PROBE-END || { echo "FAIL  probe $* did not finish"; FAILED=1; }; }
tok() { $C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python -c "import sys; sys.path[:0]=['/app','/app/deploy/staging']; from live_check import token; print(token('$1'))"; }
browser() { IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice))
  NODE_PATH=${NODE_PATH:-/usr/local/lib/node_modules_global} timeout 150 node settings_browser.js $IP "$(tok ada)" "$(tok lena)" $1 || FAILED=1
  cp /tmp/settings_$1.png "$OUT/settings_$1.png" 2>/dev/null; }
echo "start $(date +%T), phase $PHASE"; up
if [ "$PHASE" = main ]; then
run door
run count off stand-in
browser change
run count on stand-in-b
echo "== full stack down (volumes kept) and up"; $C down >/dev/null 2>&1; echo "containers after down: $($C ps -aq | wc -l)"; up
run count on stand-in-b
browser read
else
run change; run count on stand-in-b
echo "== model service stopped"; $C stop model >/dev/null 2>&1
run outage
echo "model after the checks: $(docker inspect -f '{{.State.Status}}' $($C ps -aq model))"; $C start model >/dev/null 2>&1; sleep 8
echo "== approved send while air-gapped (observation)"; run send
echo "== planted break: each desktop keeps its own settings (holder=None). This count must FAIL."
sed -i 's/holder=top.settings)/holder=None)/' staging/slice_service.py; grep -c 'holder=None)' staging/slice_service.py
$C restart slice >/dev/null 2>&1; $C up -d --wait --wait-timeout 200 slice >/dev/null 2>&1
before=$FAILED; run count on stand-in-b > "$T/plant.txt"; FAILED=$before; cat "$T/plant.txt"
if grep -q '^FAIL' "$T/plant.txt"; then echo "PASS  planted break goes red"; else echo "FAIL  planted break stayed green"; FAILED=1; fi
fi
echo "end $(date +%T); failed=$FAILED"; exit $FAILED
