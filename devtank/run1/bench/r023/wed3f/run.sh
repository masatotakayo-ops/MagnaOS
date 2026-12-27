#!/bin/sh
# sh run.sh [project] [smoke]: one command. Fresh stack, L1 checks twice, Keycloak outage, optional smoke, down -v.
W=$(cd "$(dirname "$0")" && pwd); P=${1:-r23c4}; T=$(mktemp -d); cp -r "$W/master/." "$T/"; rm -f "$T/deploy/.env"
dc() { docker compose -p "$P" -f "$T/deploy/compose.yaml" --env-file "$T/deploy/.env" "$@"; }
trap 'dc down -v >/dev/null 2>&1; rm -rf "$T"' EXIT
sh "$T/deploy/up.sh" "$P" || exit 1
if [ "$2" = smoke ]; then sh "$T/deploy/smoke.sh" "$P" 2>&1; exit $?; fi
if [ "$2" = tail ]; then  # one of the last scripts of smoke.sh alone (TAIL=name), for a loaded machine
  PW=$(sed -n 's/^STAGING_PASSWORD=//p' "$T/deploy/.env")
  for f in $TAILPRE; do docker exec -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 "$(dc ps -q slice)" python deploy/staging/$f.py 2>&1; done
  for f in ${TAIL:-workspace_check}; do sh "$T/deploy/$f.sh" "$P" 2>&1; echo "$f exit $?"; done; exit 0
fi
B=http://$(dc port slice 8765); PW=$(sed -n 's/^STAGING_PASSWORD=//p' "$T/deploy/.env"); echo "base $B"
python3 "$W/codes.py" "$B" "$PW" up "$T/cookie"; a=$?
for n in first second; do timeout 90 node "$W/served.js" "$B" lena "$PW" $n $([ $n = first ] && echo "$W/out/served.png"); done
kc=$(dc ps -q keycloak); docker stop "$kc" >/dev/null
python3 "$W/codes.py" "$B" "$PW" down "$T/cookie"; b=$?
echo "keycloak after the checks: $(docker inspect -f '{{.State.Status}}' "$kc") (want exited)"
docker start "$kc" >/dev/null; i=0; while [ "$(docker inspect -f '{{.State.Health.Status}}' "$kc")" != healthy ] && [ $i -lt 90 ]; do sleep 2; i=$((i+1)); done
python3 "$W/codes.py" "$B" "$PW" back; c=$?
echo "codes exit $a $b $c"
