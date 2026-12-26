#!/bin/sh
# sh run.sh <project>   from bench/r017/wf81c: full stack, two jobs, twice, with a slice restart between start and finish.
cd "$(dirname "$0")/master" && P=$1
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
sh deploy/up.sh $P || { $C down -v; rm -f deploy/.env; exit 1; }
PW=$(grep STAGING deploy/.env | cut -d= -f2); rc=0
X="$C exec -T -e PW=$PW slice python deploy/staging"
for round in 1 2; do
  echo "== round $round: start"; $X/two_desktops.py start || rc=1
  echo "== round $round: restart slice"; $C restart slice >/dev/null 2>&1; $C up -d --wait slice >/dev/null 2>&1 || rc=1
  echo "== round $round: finish"; $X/two_desktops.py finish || rc=1
done
echo "== the older staging check"; $X/up_check.py || rc=1
$C down -v >/dev/null 2>&1; rm -f deploy/.env
echo "exit $rc"; exit $rc
