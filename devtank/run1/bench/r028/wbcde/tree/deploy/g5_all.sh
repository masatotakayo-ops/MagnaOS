#!/bin/sh
# sh deploy/g5_all.sh <project> [wizard|restart|work|arabic|places|admin|outage|down|all] : ONE stack, started empty, checked in order, down -v.
# "all" runs the six stages in one command (about 30 min). The stages exist for callers with a time limit:
# the stack and its data stay up between them, and "outage" (or any failed "wizard") ends with down -v.
D=$(cd "$(dirname "$0")" && pwd); P=$1; K=${2:-all}
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
export MO=moe NODE_PATH=${NODE_PATH:-$(npm root -g)} SHOTS=${SHOTS:-$D/../../shots-$P}; mkdir -p "$SHOTS"
S=$(date +%s); R=0
at() { echo "## $1 at $(($(date +%s)-S)) s"; }
down() { $C down -v --remove-orphans >/dev/null 2>&1; rm -f "$D/.env"; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"; }
env_of() { sed -n "s/^$1=//p" "$D/.env"; }
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice); }
pw() { export CODE=$(env_of AURORA_SETUP_CODE) PW="pw-$(env_of STAGING_PASSWORD | cut -c1-20)"; }
run() { timeout 250 node "$D/g5_browser.js" $(ip) "$1" || R=1; }
wizard() {
  [ -f "$D/.env" ] && { echo "deploy/.env exists: use a fresh copy of the tree"; exit 2; }
  down
  AURORA_REALM=./staging/realm_empty.json timeout 450 sh "$D/up.sh" "$P" > "$SHOTS/up.log" 2>&1 || { tail -20 "$SHOTS/up.log"; $C logs --tail 15 keycloak slice; down; exit 1; }
  at "empty stack up"; pw
  run setup; at "wizard done"
  run change; at "settings changed"
}
restart() {
  pw
  $C down >/dev/null 2>&1; echo "stack down, volumes kept: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"
  timeout 450 sh "$D/up.sh" "$P" > "$SHOTS/up2.log" 2>&1 || { tail -20 "$SHOTS/up2.log"; down; exit 1; }
  at "stack up again"
  run read; run verify; at "read back"
  $C exec -T -e PYTHONDONTWRITEBYTECODE=1 slice python - <<'PY' || R=1
import glob, os, sys; sys.path[:0] = ['/app']
from aurora_slice.ledger import check_folder
bad = 0; got = {}
for f in sorted(glob.glob('/data/*/ledger.jsonl')):
    d = os.path.dirname(f); problems, es = check_folder(d); bad += len(problems)
    got[os.path.basename(d)] = sorted(e['data']['key'] for e in es if e['type'] == 'setting.changed')
top = got.pop('_workspace', [])
ok = not bad and top == ['aur.worker_answer', 'sys.airgap', 'sys.model', 'sys.model'] and not any(got.values()) and len(got) >= 3
print("%s  workspace chain holds the wizard's model and the 3 changes once each, %d desktop chains hold none (%s, %d verify problems)" % ("PASS" if ok else "FAIL", len(got), top, bad))
sys.exit(not ok)
PY
  run revert; at "settings set back"
}
work() {
  pw
  echo "--- Ask, Work, Decide, Ledger"; ADMIN=omar STAGING_PASSWORD="$PW" timeout 300 python3 -B "$D/screens_check.py" "$P" "$SHOTS" || R=1; at "screens checked"
  echo "--- People, Groups, Agents, Meetings"; ADMIN=omar STAGING_PASSWORD="$PW" timeout 300 python3 -B "$D/team_check.py" "$P" "$SHOTS" || R=1; at "team checked"
}
arabic() {
  pw
  echo "--- English and Arabic at 1280 by 800 and 360 px"; QUICK=1 VIEWS=wide:1280x800,narrow:360x740 timeout 400 python3 -B "$D/forward.py" $(ip) node "$D/arabic_check.js" "$SHOTS" || R=1; at "languages checked"
  echo "--- People to Search: every string Arabic, right to left, 360 px and 1280 by 800"; PW="$PW" WHO=lena timeout 280 python3 -B "$D/forward.py" $(ip) node "$D/arabic_windows.js" "$SHOTS" || R=1; at "windows checked"
}
places() {
  pw
  echo "--- Inbox, Calendar, Files: backed by their GET, no sample, empty when blocked"; export PROJECT=$P DEPLOY="$D"
  STAGING="$PW"; PW="$STAGING" timeout 200 node "$D/places_backing.js" || R=1; at "backing probed"
  echo "--- the same three windows against the services"; USED=1 BOSS=omar timeout 390 node "$D/places_check.js" || R=1; at "places checked"
}
admin() {
  pw
  export DESK=plant SAVE="$SHOTS/old_token"
  adm() { timeout 250 node "$D/admin_check.js" $(ip) $(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q model)) "$1"; }
  again() { $C restart slice >/dev/null 2>&1; timeout 150 $C up -d --wait slice >/dev/null 2>&1; }
  echo "--- Admin center: roles, budgets, old tokens"; adm fold || R=1; at "admin checks"
  again; adm again || R=1; at "old token after a slice restart"
  # planted break: the door check removed from the live code; the same check MUST go red
  F="$D/../aurora_slice/admin.py"; cp "$F" "$SHOTS/admin.py.keep"
  sed -i 's/raise perm.Refused("your role changed: sign in again")/pass/' "$F"; again
  adm again > "$SHOTS/plant.log" 2>&1
  if grep -q '^FAIL  after a slice restart' "$SHOTS/plant.log"; then echo "PASS  door plant went red:"; else echo "FAIL  door plant did not go red"; R=1; fi
  sed 's/^/  [plant] /' "$SHOTS/plant.log" | cut -c1-300
  cp "$SHOTS/admin.py.keep" "$F"; again; at "door check restored"
}
outage() {
  pw
  echo "--- the service killed, paused, and answering 503 under open Work, Decide, and Ledger"
  PROJECT=$P ENVFILE="$D/.env" BOSS=omar USED=1 timeout 520 node "$D/outage_browser.js" $(ip) || R=1; at "outage checked"
}
case $K in
  wizard) wizard;;
  restart) restart;;
  work) work;;
  arabic) arabic;;
  places) places;;
  admin) admin;;
  outage) outage; down;;
  down) down;;
  all) trap down EXIT; wizard; restart; work; arabic; places; admin; outage;;
esac
echo "g5_all $K: exit $R"; exit $R
