#!/bin/sh
# sh run.sh MODE...   modes: smoke outage restart refusal. One fresh stack, the named checks, down -v.
cd "$(dirname "$0")/master" || exit 1
P=${P:-r19c001}
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
rm -f deploy/.env
trap '$C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
sh deploy/up.sh $P >../up.log 2>&1 || { tail -20 ../up.log; exit 1; }
echo "stack up at $(date -u +%T), load:$(uptime | sed 's/.*average://')"
for m in "$@"; do
  echo "===== $m ($(date -u +%T))"
  case $m in
    smoke) sh deploy/smoke.sh $P ;;
    outage) sh deploy/outage_check.sh $P ;;
    restart) sh deploy/restart_check.sh $P ;;
    yes) $C exec -T -e PW="$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)" -e PYTHONDONTWRITEBYTECODE=1 slice python -c '
import sys; sys.path[:0]=["/app","/app/deploy/staging"]
from live_check import call, state
for d in ("plant","finance"):
    for i,x in state(d,"ada")["decide"].items():
        if x["title"].startswith("Set up"): print("ada sets up", d, call("/decide","ada",{"id":i,"decision":"approve","desktop":d})[0])' ;;
  esac
  rc=$?; echo "===== $m end rc=$rc ($(date -u +%T))"
done
