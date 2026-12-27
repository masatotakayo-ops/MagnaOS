#!/bin/sh
# sh run.sh <project> <off|on> <step>...   steps: up smoke kill restart join down
# TREE=red_2line runs the tree with only E0114's two lines. "down" removes the stack and its volumes.
W=$(cd "$(dirname "$0")" && pwd)
cd "$W/${TREE:-master}" || exit 1
P=$1; export AURORA_SECOND_PERSON=$2; shift 2
export PYTHONDONTWRITEBYTECODE=1
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
for step in "$@"; do
  echo "===== $step second_person=$AURORA_SECOND_PERSON ($(date -u +%T), load$(uptime | sed 's/.*average://'))"
  case $step in
    up) rm -f deploy/.env; sh deploy/up.sh $P 2>&1 | tail -9; grep SECOND deploy/.env ;;
    smoke) sh deploy/smoke.sh $P 2>&1 ;;
    kill) sh deploy/verify_kill_check.sh $P 2>&1 ;;
    restart) sh deploy/restart_check.sh $P 2>&1 ;;
    join) timeout 280 python3 deploy/join_live.py $P 2>&1 ;;
    down) $C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers" ;;
  esac
  echo "exit $step: $?"
done
