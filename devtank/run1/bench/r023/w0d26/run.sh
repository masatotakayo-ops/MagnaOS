#!/bin/sh
# sh run.sh [TREE] : start the stack from tree/, measure every screen twice (as served, and with the bridge's own
# broken mode), tear down. Writes measured.json and measured_naive.json.
W=$(cd "$(dirname "$0")" && pwd); [ -n "$1" ] && { rm -rf "$W/tree"; cp -r "$1" "$W/tree"; }
cd "$W/tree/deploy" || exit 1; P=r23c1
C="docker compose -p $P -f compose.yaml -f $W/ports.yaml --env-file .env"
trap '$C down -v >/dev/null 2>&1; rm -f .env' EXIT
rnd() { od -An -N32 -tx1 /dev/urandom | tr -d ' \n'; }
( umask 077; for n in DB_PASSWORD REDIS_PASSWORD BUZZ_RELAY_KEY BUZZ_HOOK_SECRET KC_ADMIN_PASSWORD STAGING_PASSWORD LIVEKIT_SECRET AURORA_BUZZ_SEED; do echo "$n=$(rnd)"; done > .env; echo AURORA_SECOND_PERSON=off >> .env )
$C up -d --wait --wait-timeout 300 >"$W/up.log" 2>&1 || { tail -20 "$W/up.log"; exit 1; }
PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env)
tok() { $C exec -T -e PW="$PW" slice python -c "import sys;sys.path[:0]=['/app','/app/deploy/staging'];import live_check as l;print(l.token('lena'))" | tr -d '\r\n'; }
URL=http://$($C port slice 8765)
# one real job, so the backend has something to show
$C exec -T -e PW="$PW" slice python -c "import sys;sys.path[:0]=['/app','/app/deploy/staging'];import live_check as l;print(l.say('plant',l.story['plant']['request']))" > "$W/job.log" 2>&1
for m in served naive; do out=$W/measured.json; [ $m = naive ] && out=$W/measured_naive.json
  NODE_PATH=$(npm root -g) timeout 240 node "$W/measure.js" "$URL" "$(tok)" $m "$out" || echo "measure $m failed"; done
echo done
