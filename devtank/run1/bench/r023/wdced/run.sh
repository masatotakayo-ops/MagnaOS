#!/bin/sh
# sh run.sh <project> <step>...   steps: up smoke gate ask browser desktop outage workspace restart kill. Always ends with down -v.
W=$(cd "$(dirname "$0")" && pwd); cd "$W/master" || exit 1
P=$1; shift
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
done_() { $C down -v >/dev/null 2>&1; rm -f deploy/.env; find . -name __pycache__ -prune -exec rm -rf {} +; echo "down: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers left"; }
trap done_ EXIT; trap 'exit 1' INT TERM
for step in "$@"; do
  echo "===== $step ($(date -u +%T), load$(uptime | sed 's/.*average://'))"
  case $step in
    up) rm -f deploy/.env; sh deploy/up.sh $P 2>&1 | tail -9 ;;
    smoke) sh deploy/smoke.sh $P 2>&1 ;;
    ask) $C exec -T -e PW="$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/ask_check.py 2>&1 ;;
    browser) SHOT="$W/ask.png" PYTHONDONTWRITEBYTECODE=1 timeout 200 python3 deploy/ask_browser.py $P 2>&1 ;;
    gate) $C exec -T -e PW="$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/gate_check.py 2>&1 ;;
    desktop|outage|workspace) sh deploy/${step}_check.sh $P 2>&1 ;;
    restart) sh deploy/restart_check.sh $P 2>&1 ;;
    kill) sh deploy/verify_kill_check.sh $P 2>&1 ;;
  esac
  echo "exit $step: $?"
done
