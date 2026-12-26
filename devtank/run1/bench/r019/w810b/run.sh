#!/bin/sh
# sh run.sh [project] [smoke]  : fresh stack, desktop checks, restart the slice, tear down.
# With "smoke" as the second word: fresh stack, deploy/smoke.sh once, restart check, tear down.
cd "$(dirname "$0")/master" || exit 1
P=${1:-r19c003}
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
rm -f deploy/.env
trap '$C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
sh deploy/up.sh $P 2>&1 | tail -8
if [ "$2" = smoke ]; then sh deploy/smoke.sh $P; echo "===== restart check"; sh deploy/restart_check.sh $P; exit; fi
PW=$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)
KCPW=$(sed -n 's/^KC_ADMIN_PASSWORD=//p' deploy/.env)
run() { $C exec -T -e PW="$PW" -e KCPW="$KCPW" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/desk_check.py "$@"; }
echo "===== desktop checks"; run
echo "===== hold, restart the slice, finish"; run hold
$C restart slice >/dev/null 2>&1; $C up -d --wait --wait-timeout 300 >/dev/null 2>&1 || $C logs --tail 20 slice
run finish
$C exec -T slice python deploy/staging/slice_service.py health; echo "health exit $?"
