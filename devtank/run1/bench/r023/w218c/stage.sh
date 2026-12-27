#!/bin/sh
# sh stage.sh <project>: stack up, brand walk on it, down -v. One command, nothing left.
cd "$(dirname "$0")" || exit 1
rm -rf stage && cp -r master stage && P=$1 && C="docker compose -p $P -f stage/deploy/compose.yaml --env-file stage/deploy/.env"
trap '$C down -v >/dev/null 2>&1; rm -rf stage; echo "down: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers left"' EXIT
sh stage/deploy/up.sh $P 2>&1 | tail -8
PYTHONDONTWRITEBYTECODE=1 python3 -B staging.py stage $P
