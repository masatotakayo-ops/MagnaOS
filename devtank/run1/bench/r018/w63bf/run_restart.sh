# changed tree: fresh stack, approve the two groups (up_check), then down and up
cd /home/user/MagnaOS/devtank/run1/bench/r018/w63bf/master && trap 'docker compose -p r18c3 -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -f deploy/.env' EXIT
sh deploy/up.sh r18c3 >/dev/null 2>&1 || exit 1
docker compose -p r18c3 -f deploy/compose.yaml --env-file deploy/.env exec -T -e PYTHONDONTWRITEBYTECODE=1 -e PW="$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)" slice python deploy/staging/up_check.py | tail -1
sh deploy/restart_check.sh r18c3
