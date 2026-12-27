#!/bin/sh
# sh run.sh <project> <tree: master|red> <step>...   steps: up check smoke restart down
cd "$(dirname "$0")/$2" || exit 1
P=$1; shift 2
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
trap 'case "$*" in *down*) $C down -v >/dev/null 2>&1; rm -f deploy/.env;; esac' EXIT
for step in "$@"; do
  echo "===== $step ($(date -u +%T), load$(uptime | sed 's/.*average://'))"
  case $step in
    up) rm -f deploy/.env; sh deploy/up.sh $P 2>&1 | tail -9 ;;
    check) sh deploy/workspace_check.sh $P 2>&1 ;;
    smoke) sh deploy/smoke.sh $P 2>&1 ;;
    restart) sh deploy/restart_check.sh $P 2>&1 ;;
    time) $C exec -T slice python -c 'import subprocess,time,glob
for f in sorted(glob.glob("/data/*/ledger.jsonl")): print(f, sum(1 for _ in open(f)), "entries")
t=time.time(); r=subprocess.run(["python","deploy/staging/slice_service.py","health"],capture_output=True); print("health exit", r.returncode, "%.2f s"%(time.time()-t))' 2>&1 ;;
    down) $C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers" ;;
  esac
  echo "exit $step: $?"
done
