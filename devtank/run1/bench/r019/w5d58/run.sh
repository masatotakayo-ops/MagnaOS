#!/bin/sh
# sh run.sh [project] : fresh staging stack, one smoke run, tear down (needs Docker, about 4 min)
cd "$(dirname "$0")/master" || exit 1
P=${1:-r19c006}
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
rm -f deploy/.env
trap '$C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
timeout 250 sh deploy/up.sh $P 2>&1 | tail -10
SMOKE_WAIT=60 timeout 280 sh deploy/smoke.sh $P
