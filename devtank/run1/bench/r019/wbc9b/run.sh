#!/bin/sh
# sh run.sh base|master [smoke]: fresh stack (project r19c4), outage check, optional smoke, tear down.
cd "$(dirname "$0")/$1" || exit 1
P=r19c4
rm -f deploy/.env
trap 'docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
sh deploy/up.sh $P >/dev/null 2>&1 || { echo "up failed"; exit 1; }
sh deploy/outage_check.sh $P
[ "$2" = smoke ] && { echo "== smoke"; sh deploy/smoke.sh $P; }
