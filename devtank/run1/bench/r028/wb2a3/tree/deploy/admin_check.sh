#!/bin/sh
# sh deploy/admin_check.sh <project> : one command against an EMPTY stack, ends with down -v. Use a fresh copy
# of the tree: it removes the door check from aurora_slice/admin.py to prove the check can see it.
D=$(cd "$(dirname "$0")" && pwd); P=$1
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
[ -f "$D/.env" ] && { echo "deploy/.env exists: use a fresh copy of the tree"; exit 2; }
trap '$C down -v --remove-orphans >/dev/null 2>&1; rm -f "$D/.env"; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"' EXIT
export NODE_PATH=${NODE_PATH:-$(npm root -g)} SHOTS=${SHOTS:-/tmp/adm-$P}; mkdir -p "$SHOTS"; export SAVE="$SHOTS/old_token"
S=$(date +%s); R=0
at() { echo "## $1 at $(($(date +%s)-S)) s"; }
AURORA_REALM=./staging/realm_empty.json timeout 400 sh "$D/up.sh" "$P" > "$SHOTS/up.log" 2>&1 || { tail -20 "$SHOTS/up.log"; $C logs --tail 15 keycloak slice; exit 1; }
at "empty stack up"
env_of() { sed -n "s/^$1=//p" "$D/.env"; }
export CODE=$(env_of AURORA_SETUP_CODE) PW="pw-$(env_of STAGING_PASSWORD | cut -c1-20)"
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q $1); }
run() { timeout 150 node "$D/admin_check.js" $(ip slice) $(ip model) "$1"; }
run main || R=1; at "admin checks"
$C restart slice >/dev/null 2>&1; timeout 120 $C up -d --wait slice >/dev/null 2>&1; at "slice restarted"
run again || R=1
# second plant: the page code is read on every load, so no restart is needed
cp "$D/../aurora_slice/admin_screen.js" "$SHOTS/screen.js"
sed -i '/KEEP PICK/s/.*/ } }/' "$D/../aurora_slice/admin_screen.js"
run pick > "$SHOTS/pick.log" 2>&1
if grep -q '^FAIL  the picked role Viewer survives' "$SHOTS/pick.log"; then echo "PASS  redraw plant went red:"; else echo "FAIL  redraw plant did not go red"; R=1; fi
sed 's/^/  [plant] /' "$SHOTS/pick.log"
cp "$SHOTS/screen.js" "$D/../aurora_slice/admin_screen.js"
python3 - "$D/../aurora_slice/admin.py" <<'PY'
import sys; p = sys.argv[1]; s = open(p).read(); a = 'raise perm.Refused("your role changed: sign in again")'
assert s.count(a) == 1; open(p, "w").write(s.replace(a, "pass"))
PY
$C restart slice >/dev/null 2>&1; timeout 120 $C up -d --wait slice >/dev/null 2>&1; at "slice restarted with the door check removed"
run plant > "$SHOTS/plant.log" 2>&1
# red for the right reason: the approval went through and it is the old token that was not refused
if grep -q '^PASS  approve answers 200' "$SHOTS/plant.log" && grep -q '^FAIL  bob demoted' "$SHOTS/plant.log"; then echo "PASS  plant went red:"; else echo "FAIL  plant did not go red where it should"; R=1; fi
sed 's/^/  [plant] /' "$SHOTS/plant.log"
$C logs slice 2>&1 | grep -i -E "error|traceback" | head -5
echo "admin_check: exit $R"; exit $R
