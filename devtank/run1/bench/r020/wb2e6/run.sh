#!/bin/sh
# sh run.sh <red|master> [steps]: fresh stack, the named steps, tear down. Steps: kill smoke restart
cd "$(dirname "$0")/$1" || exit 1
shift
P=r20c004
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
rm -f deploy/.env
trap '$C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
sh deploy/up.sh $P 2>&1 | tail -10
for step in ${@:-kill kill}; do
  echo "===== $step ($(date +%T))"
  case $step in
    kill) sh deploy/verify_kill_check.sh $P;;
    smoke) sh deploy/smoke.sh $P;;
    restart) sh deploy/restart_check.sh $P;;
  esac
  echo "exit $step: $?"
done
