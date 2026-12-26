#!/bin/sh
# sh run.sh <project> <step>...   steps: up smoke restart join down   (one stack; "down" removes it)
cd "$(dirname "$0")/master" || exit 1
P=$1; shift
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
for step in "$@"; do
  echo "===== $step ($(date -u +%T), load$(uptime | sed 's/.*average://'))"
  case $step in
    up) rm -f deploy/.env; sh deploy/up.sh $P 2>&1 | tail -9 ;;
    smoke) sh deploy/smoke.sh $P 2>&1 ;;
    restart) sh deploy/restart_check.sh $P 2>&1 ;;
    join) PYTHONDONTWRITEBYTECODE=1 timeout 280 python3 deploy/join_live.py $P 2>&1 ;;
    down) $C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers" ;;
  esac
  echo "exit $step: $?"
done
