#!/bin/sh
# sh run.sh : empty stack up, wizard driven in Chromium, state before and after, restart, 4 live plants, down -v.
W=$(cd "$(dirname "$0")" && pwd); P=r24c003; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
trap '$C down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
export NODE_PATH=${NODE_PATH:-/usr/local/lib/node_modules_global}
mkdir -p "$W/out"; export SHOTS="$W/out"
S=$(date +%s)
AURORA_REALM=./staging/realm_empty.json timeout 330 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; $C logs --tail 15 keycloak slice; exit 1; }
echo "stack up in $(($(date +%s)-S)) s"
env_of() { sed -n "s/^$1=//p" deploy/.env; }
export CODE=$(env_of AURORA_SETUP_CODE) PW="pw-$(env_of STAGING_PASSWORD | cut -c1-20)"
ADMIN=$(env_of KC_ADMIN_PASSWORD)
state() { $C exec -T -e PYTHONDONTWRITEBYTECODE=1 slice python - "$ADMIN" < "$W/state.py"; }
asked() { $C exec -T model python -c 'import urllib.request as u;print("model service was asked for:",u.urlopen("http://127.0.0.1:11434/asked").read().decode())'; }
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice); }
door() { n=0; until $C exec -T slice python -c 'import urllib.request as u,sys
try: u.urlopen("http://127.0.0.1:8765/state", timeout=4)
except Exception as e: sys.exit(0 if getattr(e,"code",0)==401 else 1)
sys.exit(1)' >/dev/null 2>&1; do sleep 2; n=$((n+1)); [ $n -lt 45 ] || { echo "FAIL slice did not come back"; return 1; }; done; }
# the last model asked must be the one chosen in the wizard
model_ok() { out=$(asked); echo "$out"; case "$out" in *'"stand-in-large"]') echo "PASS  the model chosen at setup is the one asked";; *) echo "FAIL  the model chosen at setup is the one asked"; return 1;; esac; }
echo "=== state BEFORE"; state | tee "$W/out/state_before.txt"
echo "=== wizard run"; timeout 150 node "$W/browser.js" $(ip) setup > "$W/out/browser.txt" 2>&1; R=$?; cat "$W/out/browser.txt"
model_ok || R=1
echo "=== state AFTER"; state | tee "$W/out/state_after.txt"
echo "=== restart of the slice"; $C restart slice >/dev/null 2>&1; door
timeout 90 node "$W/browser.js" $(ip) verify > "$W/out/restart.txt" 2>&1 || R=1; grep -E "FAIL|checks failed" "$W/out/restart.txt"; model_ok || R=1
$C exec -T slice python deploy/staging/slice_service.py health >/dev/null 2>&1 && echo "PASS  health: every ledger verifies" || { echo "FAIL  health"; R=1; }
[ $R -eq 0 ] || { echo "clean run failed, plants skipped"; exit 1; }
unset SHOTS
RED=0
for B in all_desktops no_code model_ignored setup_stays_open; do
  cp "$W/master/aurora_slice/first_run.py" aurora_slice/; cp "$W/master/deploy/staging/slice_service.py" deploy/staging/
  python3 -B "$W/plant.py" "$T/m" $B; $C restart slice >/dev/null 2>&1; door
  timeout 90 node "$W/browser.js" $(ip) verify > "$W/out/plant_$B.txt" 2>&1; V=$?; model_ok >> "$W/out/plant_$B.txt" 2>&1 || V=1
  [ $V -ne 0 ] && RED=$((RED+1)); echo "plant $B: $([ $V -ne 0 ] && echo RED || echo GREEN)"; grep -m2 '^FAIL' "$W/out/plant_$B.txt" | cut -c1-200
done
echo "live plants red: $RED of 4"; echo "clean run exit: $R"; echo "total $(($(date +%s)-S)) s"
[ $R -eq 0 ] && [ $RED -eq 4 ]
