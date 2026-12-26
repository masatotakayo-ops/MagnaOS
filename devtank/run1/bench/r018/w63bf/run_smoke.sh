# changed tree: smoke twice on a fresh stack, then down and up
cd /home/user/MagnaOS/devtank/run1/bench/r018/w63bf/master && trap 'docker compose -p r18c3 -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -f deploy/.env' EXIT
sh deploy/up.sh r18c3 >/dev/null 2>&1 || exit 1
sh deploy/smoke.sh r18c3
echo "===== second smoke run"; sh deploy/smoke.sh r18c3 | tail -1
echo "===== restart check"; sh deploy/restart_check.sh r18c3
