# changed tree: probe on a fresh stack
cd /home/user/MagnaOS/devtank/run1/bench/r018/w63bf/master && trap 'docker compose -p r18c3 -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -f deploy/.env' EXIT
sh deploy/up.sh r18c3 >/dev/null 2>&1 || exit 1
python3 /home/user/MagnaOS/devtank/run1/bench/r018/w63bf/probe.py /home/user/MagnaOS/devtank/run1/bench/r018/w63bf/master r18c3
