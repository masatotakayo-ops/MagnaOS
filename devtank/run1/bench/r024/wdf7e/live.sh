#!/bin/sh
# sh live.sh <step>... : copy of master, stack up (project r24c5), steps, down -v. steps: ask l1 brand web checks
W=$(cd "$(dirname "$0")" && pwd); P=r24c5; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m" || exit 1
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
done_() { $C down -v >/dev/null 2>&1; rm -rf "$T"; echo "down: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers left"; }
trap done_ EXIT; trap 'exit 1' INT TERM
timeout 400 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
tail -3 "$T/up.log"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)
IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice))
for s in "$@"; do echo "===== $s ($(date -u +%T), load$(uptime | sed 's/.*average://'))"
 case $s in
  ask) $C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/ask_check.py 2>&1
       PYTHONDONTWRITEBYTECODE=1 timeout 200 python3 deploy/ask_browser.py $P 2>&1 ;;
  web) $C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/web_check.py 2>&1 ;;
  l1) NODE_PATH=${NODE_PATH:-/opt/node22/lib/node_modules} timeout 170 node "$W/l1.js" $IP "$PW" 2>&1 ;;
  checks) for f in gate_check refusal_check up_check live_check meeting_check; do $C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice timeout 200 python deploy/staging/$f.py 2>&1; echo "rc $f $?"; done ;;
  brand) PYTHONDONTWRITEBYTECODE=1 timeout 250 python3 -B "$W/staging.py" "$T/m" $P 2>&1 ;;
 esac; echo "exit $s: $?"; done
