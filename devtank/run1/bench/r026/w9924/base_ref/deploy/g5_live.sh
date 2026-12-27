#!/bin/sh
# sh deploy/g5_live.sh <project> settings|screens : one command against an EMPTY stack, ends with down -v.
# Both run the setup wizard in Chromium first. settings: one Settings change, every desktop, down and up.
# screens: Work, Decide, and Ledger on the workspace the wizard built (deploy/screens_check.js).
D=$(cd "$(dirname "$0")" && pwd); P=$1; K=$2
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
[ -f "$D/.env" ] && { echo "deploy/.env exists: use a fresh copy of the tree"; exit 2; }
trap '$C down -v --remove-orphans >/dev/null 2>&1; rm -f "$D/.env"; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"' EXIT
export NODE_PATH=${NODE_PATH:-$(npm root -g)} SHOTS=${SHOTS:-/tmp/g5shots-$P}; mkdir -p "$SHOTS"
S=$(date +%s); R=0
at() { echo "## $1 at $(($(date +%s)-S)) s"; }
AURORA_REALM=./staging/realm_empty.json timeout 300 sh "$D/up.sh" "$P" > "$SHOTS/up.log" 2>&1 || { tail -20 "$SHOTS/up.log"; $C logs --tail 15 keycloak slice; exit 1; }
at "empty stack up"
env_of() { sed -n "s/^$1=//p" "$D/.env"; }
export CODE=$(env_of AURORA_SETUP_CODE) PW="pw-$(env_of STAGING_PASSWORD | cut -c1-20)"
ip() { docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice); }
run() { timeout 200 node "$D/g5_browser.js" $(ip) "$1" || R=1; }
run setup; at "wizard done"
if [ "$K" = settings ]; then
  run change; at "settings changed"
  $C down >/dev/null 2>&1; echo "stack down, volumes kept: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"
  timeout 300 sh "$D/up.sh" "$P" > "$SHOTS/up2.log" 2>&1 || { tail -20 "$SHOTS/up2.log"; exit 1; }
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
else
  ADMIN=omar STAGING_PASSWORD="$PW" timeout 300 python3 -B "$D/screens_check.py" "$P" "$SHOTS" || R=1; at "screens checked"
fi
echo "g5_live $K: exit $R"; exit $R
