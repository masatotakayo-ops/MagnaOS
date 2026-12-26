#!/bin/sh
# sh run.sh <project> <steps...>   steps: up smoke restart join down | all (= up smoke restart join down)
#   TREE=base_E0107 sh run.sh ... runs the same steps on the unchanged E0107 tree (the red run).
W=$(cd "$(dirname "$0")" && pwd); cd "$W/${TREE:-master}" || exit 1
P=${1:?project}; shift
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
export PYTHONDONTWRITEBYTECODE=1
[ "$1" = all ] && { set -- up smoke restart join down; trap '$C down -v >/dev/null 2>&1; rm -f deploy/.env' EXIT; }
for s in "$@"; do
  echo "===== $s ($(date -u +%T))"
  case $s in
    up) rm -f deploy/.env; sh deploy/up.sh $P 2>&1 | tail -9;;
    smoke) sh deploy/smoke.sh $P;;
    restart) sh deploy/restart_check.sh $P;;
    join) timeout 500 python3 deploy/join_live.py $P;;
    down) $C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers";;
  esac
  echo "===== $s exit $? ($(date -u +%T))"
done
