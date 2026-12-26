#!/bin/sh
# Does a "now: health" detection reach anyone, and how late? Slim stack: keycloak, model, slice (Buzz stand-in).
# Usage: sh live_detect.sh [project]     Runs from this folder; tears everything down at the end.
set -u
cd "$(dirname "$0")/master/deploy"
P=${1:-r18cwb4c6}
printf 'services:\n  slice:\n    environment:\n      AURORA_BUZZ: stand-in\n' > ../../slim.yaml
rnd() { od -An -N32 -tx1 /dev/urandom | tr -d ' \n'; }
(umask 077; for n in DB_PASSWORD REDIS_PASSWORD BUZZ_RELAY_KEY BUZZ_HOOK_SECRET KC_ADMIN_PASSWORD STAGING_PASSWORD LIVEKIT_SECRET AURORA_BUZZ_SEED; do echo "$n=$(rnd)"; done > .env)
dc() { docker compose -p "$P" -f compose.yaml -f ../../slim.yaml --env-file .env "$@"; }
trap 'dc down -v >/dev/null 2>&1; rm -f .env; echo torn down' EXIT
dc up -d --no-deps --wait --wait-timeout 200 keycloak model >/dev/null 2>&1 || { echo "FAIL keycloak or model did not start"; dc ps -a; exit 1; }
dc up -d --no-deps --wait --wait-timeout 100 slice >/dev/null 2>&1 || { echo "FAIL slice did not start"; dc logs slice | tail; exit 1; }
health() { docker inspect -f '{{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}}' "$(dc ps -aq "$1")"; }
echo "start: model=$(health model) slice=$(health slice)"
echo "--- break 1: the model process dies"
dc kill model >/dev/null 2>&1; sleep 6
echo "after 6 s: model=$(health model) slice=$(health slice)"
echo "rows that 'docker compose ps' (no -a) shows for model: $(dc ps model --format '{{.Service}}' | grep -c model)"
echo "restart policy of model: $(docker inspect -f '{{.HostConfig.RestartPolicy.Name}}' "$(dc ps -aq model)")"
echo "--- break 2: one byte of the signed plant ledger changes on disk"
dc exec -T slice python -B -c '
p="/data/plant/ledger.jsonl"; s=open(p).read(); assert "stands in" in s; open(p,"w").write(s.replace("stands in","stands on",1))'
t0=$(date +%s)
dc exec -T slice python -B deploy/staging/slice_service.py health >/dev/null 2>&1; echo "the health command itself, run now: exit $?"
while :; do
  h=$(health slice); el=$(($(date +%s)-t0))
  case "$h" in *unhealthy*) echo "docker shows slice unhealthy after $el s"; break;; esac
  [ "$el" -ge 280 ] && { echo "FAIL still '$h' after $el s"; break; }
  [ $((el % 60)) -lt 5 ] && echo "  t=$el s: $h"
  sleep 4
done
echo "--- who was told"
echo "slice log lines: $(dc logs --no-log-prefix slice 2>/dev/null | wc -l)"
dc restart slice >/dev/null 2>&1; sleep 8
echo "after a restart: slice=$(health slice)"
dc logs --no-log-prefix slice 2>&1 | grep -m1 -i "BadEvent\|does not verify"
echo DONE
