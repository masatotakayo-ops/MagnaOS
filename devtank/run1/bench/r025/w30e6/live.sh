#!/bin/sh
# sh live.sh [project]: empty stack, wizard, people sign in, Settings change, full down and up, 2 live plants, down -v.
W=$(cd "$(dirname "$0")" && pwd); P=${1:-r25c003}; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"; rm -f deploy/.env
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
trap '$C down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers, $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l) volumes"' EXIT
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
export AURORA_REALM=./staging/realm_empty.json
mkdir -p "$W/out"; export SHOTS="$W/out"; S=$(date +%s); R=0
stamp() { echo "## $1 at $(($(date +%s)-S)) s"; }
up() { timeout 400 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; $C logs --tail 15 keycloak slice; exit 1; }; }
env_of() { sed -n "s/^$1=//p" deploy/.env; }
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice); }
browser() { timeout $3 node "$W/browser.js" $(ip) $1 > "$W/out/$2.txt" 2>&1; V=$?; grep -E "^(FAIL|##|browser checks)" "$W/out/$2.txt"; echo "$2: $(grep -c '^PASS' "$W/out/$2.txt") PASS, $(grep -c '^FAIL' "$W/out/$2.txt") FAIL, exit $V"; return $V; }
state() { $C exec -T -e PYTHONDONTWRITEBYTECODE=1 slice python - "$(env_of KC_ADMIN_PASSWORD)" < "$W/state.py"; }
chains() { $C exec -T -e PYTHONDONTWRITEBYTECODE=1 slice python - < "$W/chains.py"; }
door() { n=0; until $C exec -T slice python -c 'import urllib.request as u,sys
try: u.urlopen("http://127.0.0.1:8765/state", timeout=4)
except Exception as e: sys.exit(0 if getattr(e,"code",0)==401 else 1)
sys.exit(1)' >/dev/null 2>&1; do sleep 2; n=$((n+1)); [ $n -lt 45 ] || { echo "FAIL slice did not come back"; return 1; }; done; }

up; stamp "stack up, empty realm"
export CODE=$(env_of AURORA_SETUP_CODE) PW="pw-$(env_of STAGING_PASSWORD | cut -c1-20)"
state | tee "$W/out/state_before.txt"
browser setup wizard 150 || R=1; stamp "wizard and three sign-ins"
state | tee "$W/out/state_after.txt"
browser change change 120 || R=1; stamp "settings changed"
chains || R=1
$C down >/dev/null 2>&1; echo "full down: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers left, volumes kept"
up; stamp "up again"
browser read after_up 120 || R=1
browser verify signin_after_up 90 || R=1
chains || R=1
$C exec -T -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/slice_service.py health >/dev/null 2>&1 && echo "PASS  health: every ledger verifies" || { echo "FAIL  health"; R=1; }
stamp "clean run done, exit $R"
[ $R -eq 0 ] || { echo "clean run failed, plants skipped"; exit 1; }
unset SHOTS; RED=0
plant() { # name file old new mode wanted-FAIL-line
  cp "$2" "$T/keep"; python3 -B -c 'import sys; f,a,b=sys.argv[1:]; s=open(f).read(); assert s.count(a)==1,a; open(f,"w").write(s.replace(a,b))' "$2" "$3" "$4" || exit 1
  $C restart slice >/dev/null 2>&1; door
  browser $5 plant_$1 100 >/dev/null; if grep -q "^FAIL  $6" "$W/out/plant_$1.txt"; then RED=$((RED+1)); echo "plant $1: RED"; grep -m1 "^FAIL  $6" "$W/out/plant_$1.txt" | cut -c1-200; else echo "plant $1: not caught by its rule"; fi
  cp "$T/keep" "$2"; }
plant every_desktop_shown aurora_slice/first_run.py '    for i, key in enumerate(mine):' '    for i, key in enumerate(sorted(named) + [desktops.MINE]):' verify "lena sees only their desktops"
plant holder_per_desktop deploy/staging/slice_service.py 'return core.Slice(story, folder, holder=top.settings)' 'return core.Slice(story, folder, holder=None)' read "read: plant does"
echo "live plants red: $RED of 2"; stamp end
[ $RED -eq 2 ]
