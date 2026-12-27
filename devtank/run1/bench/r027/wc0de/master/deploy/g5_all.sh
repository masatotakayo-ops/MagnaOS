#!/bin/sh
# sh deploy/g5_all.sh <project> [wizard|restart|work|truth|arabic|down|all] : ONE stack, started empty, checked in order, down -v.
# "all" runs the three stages in one command (about 20 min). The stages exist for callers with a time limit:
# the stack and its data stay up between them, and "arabic" (or any failed "wizard") ends with down -v.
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
truth() {
  pw
  echo "--- nothing invented: every window, panel, and mode"; USER_A=lena USER_B=pete PW="$PW" timeout 300 python3 -B "$D/forward.py" $(ip) node "$D/truth_walk.js" || R=1; at "walk done"
}
arabic() {
  pw
  echo "--- English and Arabic at 1280 by 800 and 360 px"; QUICK=1 VIEWS=wide:1280x800,narrow:360x740 timeout 400 python3 -B "$D/forward.py" $(ip) node "$D/arabic_check.js" "$SHOTS" || R=1; at "languages checked"
}
case $K in
  wizard) wizard;;
  restart) restart;;
  work) work;;
  truth) truth;;
  arabic) arabic; down;;
  down) down;;
  all) trap down EXIT; wizard; restart; work; truth; arabic;;
esac
echo "g5_all $K: exit $R"; exit $R
