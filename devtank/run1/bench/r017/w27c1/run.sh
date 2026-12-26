#!/bin/sh
# One command: sh bench/r017/w27c1/run.sh  (about 3 minutes; needs the pre-built images). Nothing is left behind.
# A: the base stack (w4532 + unchanged slice): story done, kind 9 events in the relay.
# B: the changed stack: story, relay rows, buzz_check, slice restart, smoke.sh.
# C: planted break: the checker is not a member of the private group.
W=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); P=r17c3
cp -r "$W/master" "$T/b"; cp -r "$W/master" "$T/a"
rm -rf "$T/a/deploy" "$T/a/aurora_slice/buzz_relay.py"; cp -r "$W/deploy.before" "$T/a/deploy"
C() { docker compose -p $P -f "$T/$X/deploy/compose.yaml" --env-file "$T/$X/deploy/.env" "$@"; }
up()   { sh "$T/$X/deploy/up.sh" $P >"$T/up.log" 2>&1 || { tail -20 "$T/up.log"; C logs slice | tail -30; }; }
down() { C down -v >/dev/null 2>&1; }
story() { C exec -T -e PW="$(grep STAGING "$T/$X/deploy/.env" | cut -d= -f2)" slice python deploy/staging/up_check.py 2>&1; }
sql()  { C exec -T postgres psql -U buzz -d buzz -tAc "$1"; }
rows() { echo "relay rows: kind-9 events: $(sql 'select count(*) from events where kind=9')"
         sql "select c.name, c.channel_type, c.visibility, e.content from events e join channels c on c.id=e.channel_id where e.kind=9 order by e.created_at"; }
trap 'down; rm -rf "$T"' EXIT
echo "=== A: base stack"; X=a; up; story; rows; down
echo "=== B: changed stack"; X=b; up; story; rows
echo "members of the story group:"
sql "select m.role, count(*) from channel_members m join channels c on c.id=m.channel_id where c.name='Plant leads' and m.removed_at is null group by 1 order by 1"
echo "--- buzz_check"; C exec -T slice python deploy/staging/buzz_check.py 2>&1
echo "--- restart the slice (group is provisioned a second time)"; C restart slice >/dev/null 2>&1; C up -d --wait slice >/dev/null 2>&1; C ps slice --format '{{.Service}} {{.Health}}'
echo "--- smoke"; SVC_AURORA=slice COMPOSE_OPTS="--env-file $T/b/deploy/.env" sh "$T/b/deploy/smoke.sh" $P
echo "=== C: planted break, checker not a member"; down; AURORA_BUZZ_AGENTS=yield-analyst; export AURORA_BUZZ_AGENTS; up; story; rows
