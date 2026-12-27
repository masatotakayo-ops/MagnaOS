#!/bin/sh
# sh run.sh team [base]: copy of master (or of E0124 with only this check added), stack up, one check, down -v.
W=$(cd "$(dirname "$0")" && pwd); P=r25c002; T=$(mktemp -d)
if [ "$2" = base ]; then cp -r "$W/../../r024/w55d5/master" "$T/m"; cp "$W/master/deploy/team_check.js" "$W/master/deploy/team_check.py" "$W/master/deploy/agent_runner.py" "$T/m/deploy/"
else cp -r "$W/master" "$T/m"; fi
cd "$T/m"; rm -f deploy/.env
trap "exit 1" TERM INT
trap 'docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
timeout 450 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
mkdir -p "$W/out/shots"
case $1 in
  team) timeout 290 python3 -B deploy/team_check.py $P "$W/out/shots";;
  smoke) timeout 500 sh deploy/smoke.sh $P;;
  rest) timeout 400 sh -c 'for f in ${REST:-desktop_check.sh outage_check.sh workspace_check.sh}; do sh deploy/$f r25c002; echo "rc $f $?"; done';;
  screens) timeout 290 python3 -B deploy/screens_check.py $P "$W/out/shots";;
esac
echo "exit $1 $?"
[ "$KEEPLOG" ] && docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env logs slice | tail -30
