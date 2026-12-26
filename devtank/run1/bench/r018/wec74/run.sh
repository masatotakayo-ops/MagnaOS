#!/bin/sh
# sh run.sh [project]  : fresh stack, psql anchor, smoke twice, restart check, tear down (about 5 min)
cd "$(dirname "$0")/master" || exit 1
P=${1:-r18c006}
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
rm -f deploy/.env
trap '$C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
sh deploy/up.sh $P 2>&1 | tail -8
sql() { $C exec -T postgres psql -U buzz -d buzz -tAc "$1"; }
echo "relay channels in PostgreSQL before any yes: $(sql 'select count(*) from channels')"
echo "===== first smoke run"; sh deploy/smoke.sh $P
echo "relay channels in PostgreSQL after: $(sql 'select count(*) from channels')"
if [ -z "$ONCE" ]; then
echo "===== second smoke run"; sh deploy/smoke.sh $P | grep -E 'FAIL|^COUNT|held|warning|^smoke'
echo "===== restart check"; sh deploy/restart_check.sh $P
fi
