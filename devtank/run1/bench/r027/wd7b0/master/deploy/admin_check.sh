#!/bin/sh
# sh deploy/admin_check.sh <project> live|plants : one command against an EMPTY stack, ends with down -v. Use a
# fresh copy of the tree for each: "plants" breaks the served code on purpose to prove the checks can see it.
D=$(cd "$(dirname "$0")" && pwd); P=$1; K=$2
case $K in live|plants) ;; *) echo "say live or plants"; exit 2;; esac
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
[ -f "$D/.env" ] && { echo "deploy/.env exists: use a fresh copy of the tree"; exit 2; }
trap '$C down -v --remove-orphans >/dev/null 2>&1; rm -f "$D/.env"; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"' EXIT
trap 'exit 1' TERM INT
export DC="$C" NODE_PATH=${NODE_PATH:-$(npm root -g)} SHOTS=${SHOTS:-/tmp/adm-$P}; mkdir -p "$SHOTS"; export SAVE="$SHOTS/old_token"
S=$(date +%s); R=0
at() { echo "## $1 at $(($(date +%s)-S)) s"; }
AURORA_REALM=./staging/realm_empty.json timeout 400 sh "$D/up.sh" "$P" > "$SHOTS/up.log" 2>&1 || { tail -20 "$SHOTS/up.log"; $C logs --tail 15 keycloak slice; exit 1; }
at "empty stack up"
env_of() { sed -n "s/^$1=//p" "$D/.env"; }
export CODE=$(env_of AURORA_SETUP_CODE) PW="pw-$(env_of STAGING_PASSWORD | cut -c1-20)"
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q $1); }
run() { timeout ${T:-150} node "$D/admin_check.js" $(ip slice) $(ip model) "$1"; }
if [ $K = live ]; then
run main || R=1; at "admin checks"
# restart first: the old token lives 300 s, and the check wants "your role changed", not "expired"
$C restart slice >/dev/null 2>&1; timeout 120 $C up -d --wait slice >/dev/null 2>&1; at "slice restarted"
run again || R=1
T=420 run outage || R=1; at "outage checks"
$C exec -T -e PYTHONDONTWRITEBYTECODE=1 slice python - < "$D/admin_ledger.py" || R=1
else
run seed || R=1; at "people made"
# second plant: the page code is read on every load, so no restart is needed
cp "$D/../aurora_slice/admin_screen.js" "$SHOTS/screen.js"
sed -i '/KEEP PICK/s/.*/ } }/' "$D/../aurora_slice/admin_screen.js"
run pick > "$SHOTS/pick.log" 2>&1
if grep -q '^FAIL  the picked role Viewer survives' "$SHOTS/pick.log"; then echo "PASS  redraw plant went red:"; else echo "FAIL  redraw plant did not go red"; R=1; fi
sed 's/^/  [plant] /' "$SHOTS/pick.log"
cp "$SHOTS/screen.js" "$D/../aurora_slice/admin_screen.js"
cp "$D/staging/slice_service.py" "$SHOTS/service.py"
# plant A: only the door order is wrong (reads the renamed person). Plant B: E0141 folded as written.
python3 - "$D/staging/slice_service.py" order <<'PY'
import sys; p = sys.argv[1]; s = open(p).read()
a = "return setup.person(office.door(identity.authenticate(tok, keys, keycloak.ISSUER, keycloak.AUDIENCE, time.time()), tok))"
assert s.count(a) == 1
open(p, "w").write(s.replace(a, "return office.door(setup.person(identity.authenticate(tok, keys, keycloak.ISSUER, keycloak.AUDIENCE, time.time())), tok)"))
PY
$C restart slice >/dev/null 2>&1; timeout 120 $C up -d --wait slice >/dev/null 2>&1; at "slice restarted: door order wrong"
run plant > "$SHOTS/plant.log" 2>&1
if grep -q '^PASS  approve answers 200' "$SHOTS/plant.log" && grep -q '^FAIL  bob demoted' "$SHOTS/plant.log"; then echo "PASS  plant A went red:"; else echo "FAIL  plant A did not go red where it should"; R=1; fi
sed 's/^/  [plant A] /' "$SHOTS/plant.log"
sed -i 's/people=setup.roster)$/)/' "$D/staging/slice_service.py"
$C restart slice >/dev/null 2>&1; timeout 120 $C up -d --wait slice >/dev/null 2>&1; at "slice restarted: E0141 folded as written"
run naive > "$SHOTS/naive.log" 2>&1
if grep -q '^FAIL  approve answers 200' "$SHOTS/naive.log"; then echo "PASS  plant B went red:"; else echo "FAIL  plant B did not go red"; R=1; fi
sed 's/^/  [plant B] /' "$SHOTS/naive.log"
cp "$SHOTS/service.py" "$D/staging/slice_service.py"
fi
$C logs slice 2>&1 | grep -i -E "error|traceback" | head -5
echo "admin_check $K: exit $R"; exit $R
