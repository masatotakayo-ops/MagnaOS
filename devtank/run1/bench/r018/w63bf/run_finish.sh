# second half of deploy/restart_check.sh, for a loaded machine: start what the down/up left, finish, remove
cd /home/user/MagnaOS/devtank/run1/bench/r018/w63bf/master && trap 'docker compose -p r18c3 -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -f deploy/.env' EXIT
C="docker compose -p r18c3 -f deploy/compose.yaml --env-file deploy/.env"
$C up -d --wait --wait-timeout 200 >/dev/null 2>&1 || { $C logs --tail 20; exit 1; }
$C exec -T -e PYTHONDONTWRITEBYTECODE=1 -e PW="$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)" slice python deploy/staging/live_check.py finish
