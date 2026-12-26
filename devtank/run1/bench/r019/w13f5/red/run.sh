#!/bin/sh
# sh run.sh <project> [steps]: fresh stack, the named steps, tear down. Steps: smoke restart desktops
cd "$(dirname "$0")/master" || exit 1
P=${1:-r19c002}; shift
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
rm -f deploy/.env
trap '$C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
sh deploy/up.sh $P 2>&1 | tail -10
for step in ${@:-smoke restart desktops}; do
  echo "===== $step ($(date +%T))"
  case $step in
    smoke) sh deploy/smoke.sh $P;;
    desktops) sh deploy/desktop_check.sh $P;;
    outage) sh deploy/outage_check.sh $P;;
    restart) sh deploy/restart_check.sh $P;;
  esac
  echo "exit $step: $?"
done
[ -n "$KEEPLOG" ] && $C logs slice --tail 30
