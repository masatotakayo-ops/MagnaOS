#!/bin/sh
# sh run.sh [project] [smoke]: fresh stack, real joins (optionally smoke.sh too), tear down. About 3 to 5 min.
cd "$(dirname "$0")/master" || exit 1
P=${1:-r19c005}
rm -f deploy/.env
trap 'docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
sh deploy/up.sh $P 2>&1 | tail -9
export PYTHONDONTWRITEBYTECODE=1
[ "$2" = smoke ] && sh deploy/smoke.sh $P
python3 deploy/join_live.py $P
