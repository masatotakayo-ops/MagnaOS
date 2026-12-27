#!/bin/sh
# [AURORA_SECOND_PERSON=on] sh run.sh <project> <step>...   steps: up smoke restart join kill time
# Always tears the stack down at the end (down -v). Run one stack at a time.
cd "$(dirname "$0")/master" || exit 1
P=$1; shift
export AURORA_SECOND_PERSON="${AURORA_SECOND_PERSON:-off}"
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
trap '$C down -v >/dev/null 2>&1; rm -f deploy/.env; find . -name __pycache__ -prune -exec rm -rf {} +; echo "down: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers left"' EXIT
echo "AURORA_SECOND_PERSON=$AURORA_SECOND_PERSON tree=$(find . -type f | sort | xargs cat | sha256sum | cut -c1-16)"
for step in "$@"; do
  echo "===== $step ($(date -u +%T), load$(uptime | sed 's/.*average://'))"
  case $step in
    up) rm -f deploy/.env; sh deploy/up.sh $P 2>&1 | tail -9
        $C logs slice 2>&1 | grep 'second person' ;;
    smoke) sh deploy/smoke.sh $P 2>&1 ;;
    restart) sh deploy/restart_check.sh $P 2>&1 ;;
    join) PYTHONDONTWRITEBYTECODE=1 timeout 250 python3 deploy/join_live.py $P 2>&1 ;;
    kill) sh deploy/verify_kill_check.sh $P 2>&1 ;;
    check) sh deploy/workspace_check.sh $P 2>&1 ;;
  esac
  echo "exit $step: $?"
done
