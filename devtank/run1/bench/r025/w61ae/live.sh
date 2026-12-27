#!/bin/sh
# sh live.sh : empty stack, wizard, Settings change, effects, one live plant, down (volumes kept), up, effects, down -v.
W=$(cd "$(dirname "$0")" && pwd); P=r25c005; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"; rm -f deploy/.env
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
trap '$C down -v --remove-orphans >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers, $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l) volumes"' EXIT
export NODE_PATH=$(npm root -g) SHOTS="$W/out"; mkdir -p "$W/out"; S=$(date +%s); R=0
t() { echo "## $1 (at $(($(date +%s)-S)) s)"; }
AURORA_REALM=./staging/realm_empty.json timeout 330 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
env_of() { sed -n "s/^$1=//p" deploy/.env; }
export CODE=$(env_of AURORA_SETUP_CODE) PW="pw-$(env_of STAGING_PASSWORD | cut -c1-20)"
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice); }
door() { n=0; until $C exec -T slice python -c 'import urllib.request as u,sys
try: u.urlopen("http://127.0.0.1:8765/state", timeout=4)
except Exception as e: sys.exit(0 if getattr(e,"code",0)==401 else 1)
sys.exit(1)' >/dev/null 2>&1; do sleep 2; n=$((n+1)); [ $n -lt 45 ] || { echo "FAIL slice did not come back"; return 1; }; done; }
run() { timeout 200 node "$W/browser.js" $(ip) "$@"; }
t "wizard from an empty realm"; run setup || R=1
t "Settings change by the owner"; run change || R=1
t "effects after the change, no restart"; run effects stand-in-c || R=1
t "live plant: model questions use the wizard's own copy"; cp deploy/staging/slice_service.py "$T/keep.py"
sed -i 's/asked = model.Model()$/asked = model.Model(name="stand-in-b")/' deploy/staging/slice_service.py
grep -c 'name="stand-in-b"' deploy/staging/slice_service.py; $C restart slice >/dev/null 2>&1; door
if run effects stand-in-c > "$W/out/plant.txt" 2>&1; then echo "plant GREEN (bad)"; R=1; else echo "plant RED"; grep -E "^FAIL|desktop effects|checks failed" "$W/out/plant.txt" | head -8; fi
cp "$T/keep.py" deploy/staging/slice_service.py
t "full down, volumes kept"; $C down >/dev/null 2>&1; echo "containers after down: $($C ps -aq | wc -l)"
timeout 330 sh deploy/up.sh $P > "$T/up2.log" 2>&1 || { tail -20 "$T/up2.log"; exit 1; }
t "effects after down and up"; run effects stand-in-c || R=1
$C exec -T slice python deploy/staging/slice_service.py health >/dev/null 2>&1 && echo "PASS  health: every ledger verifies" || { echo "FAIL  health"; R=1; }
t done; echo "RESULT exit $R"; exit $R
