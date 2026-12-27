#!/bin/sh
# Smoke tests against the RUNNING staging stack. Same command on the Mac and in the cloud:
#   sh deploy/smoke.sh [project]          (default project: aurora)
# The host needs only sh and docker. Every HTTP check runs inside the aurora container, so no
# host ports and no host Python are used. Exit 0 only if nothing failed.
# Settings (environment): COMPOSE (file), COMPOSE_OPTS (e.g. "--env-file x"), ONESHOT (services
# that run once and exit 0), SMOKE_WAIT (seconds to wait for "starting"), and SVC_<NAME> when a
# service has another name (SVC_AURORA, SVC_KEYCLOAK, SVC_LIVEKIT, SVC_BUZZ, SVC_REDIS, SVC_POSTGRES).
D=$(cd "$(dirname "$0")" && pwd)
P=${1:-aurora}
F=${COMPOSE:-$D/compose.yaml}
[ -z "$COMPOSE_OPTS" ] && [ -f "$D/.env" ] && COMPOSE_OPTS="--env-file $D/.env"
ONESHOT=${ONESHOT-minio-init}
: "${SVC_AURORA:=slice}" "${SVC_KEYCLOAK:=keycloak}" "${SVC_LIVEKIT:=livekit}"
: "${SVC_BUZZ:=buzz}" "${SVC_REDIS:=redis}" "${SVC_POSTGRES:=postgres}"
PASS=0; FAIL=0; SKIP=0
ok()   { PASS=$((PASS+1)); echo "PASS  $1"; }
bad()  { FAIL=$((FAIL+1)); echo "FAIL  $1"; }
skip() { SKIP=$((SKIP+1)); echo "SKIP  $1"; }
cid()  { docker ps -aq --filter "label=com.docker.compose.project=$P" \
           --filter "label=com.docker.compose.service=$1" | head -n 1; }
envof() { docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' "$1" 2>/dev/null |
            sed -n "s/^$2=//p" | head -n 1; }

# shellcheck disable=SC2086
SERVICES=$(docker compose -p "$P" -f "$F" $COMPOSE_OPTS config --services) || SERVICES=
if [ -z "$SERVICES" ]; then echo "FAIL  cannot read the services of $F"; echo "smoke: 0 passed, 1 failed, 0 skipped"; exit 1; fi

A=$(cid "$SVC_AURORA")
BUZZ_STANDIN=; [ -n "$A" ] && [ "$(envof "$A" AURORA_BUZZ)" = stand-in ] && BUZZ_STANDIN=1

# 1. every declared service is running and healthy, and has a health check
left=${SMOKE_WAIT:-180}
while [ "$left" -gt 0 ]; do
  w=; for s in $SERVICES; do c=$(cid "$s"); [ -n "$c" ] &&
    [ "$(docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{end}}' "$c")" = starting ] && w=1; done
  [ -n "$w" ] || break; sleep 3; left=$((left-3))
done
for s in $SERVICES; do
  c=$(cid "$s")
  if [ -z "$c" ]; then bad "service $s: no container"; continue; fi
  st=$(docker inspect -f '{{.State.Status}} {{.State.ExitCode}} {{if .State.Health}}{{.State.Health.Status}}{{else}}no-healthcheck{{end}}' "$c")
  case " $ONESHOT " in *" $s "*)
    case $st in "exited 0 "*) ok "service $s: ran once, exit 0";; *) bad "service $s: one-shot is $st";; esac; continue;; esac
  case $st in "running 0 healthy") ok "service $s: healthy";; *) bad "service $s: $st";; esac
done
# a required service that the compose file does not declare is a failure, not a silent gap
for s in "$SVC_AURORA" "$SVC_KEYCLOAK" "$SVC_LIVEKIT" "$SVC_BUZZ" "$SVC_REDIS" "$SVC_POSTGRES"; do
  echo "$SERVICES" | grep -qx "$s" && continue
  if [ "$s" = "$SVC_BUZZ" ] && [ -n "$BUZZ_STANDIN" ]; then skip "Buzz: stand-in (AURORA_BUZZ=stand-in), the real relay is NOT tested"
  else bad "required service $s is not in the compose file"; fi
done

# 2. Redis, PostgreSQL, and the Buzz build
c=$(cid "$SVC_REDIS")
v=$([ -n "$c" ] && docker exec "$c" sh -c 'REDISCLI_AUTH="${REDIS_PASSWORD:-$REDISCLI_AUTH}" redis-cli info server' 2>/dev/null | tr -d '\r' | sed -n 's/^redis_version://p')
case $v in 7.2.*) ok "redis version $v (pinned 7.2)";; *) bad "redis version '${v:-none}', want 7.2";; esac
c=$(cid "$SVC_POSTGRES")
v=$([ -n "$c" ] && docker exec "$c" sh -c 'psql -U "${POSTGRES_USER:-postgres}" -d "${POSTGRES_DB:-${POSTGRES_USER:-postgres}}" -tAc "select 1"' 2>/dev/null)
[ "$v" = 1 ] && ok "postgres answers a query" || bad "postgres does not answer a query"
if [ -z "$BUZZ_STANDIN" ]; then
  c=$(cid "$SVC_BUZZ"); v=$([ -n "$c" ] && docker inspect -f '{{.Config.Image}}' "$c")
  case $v in *:82f5941) ok "buzz image $v is the pinned build";; *) bad "buzz image '${v:-none}', want the build of commit 82f5941";; esac
fi

# 3. behaviour, from inside the stack
if [ -z "$A" ]; then bad "behaviour checks: no aurora container"
else
  c=$(cid "$SVC_KEYCLOAK")
  KC_USER=$([ -n "$c" ] && envof "$c" KC_BOOTSTRAP_ADMIN_USERNAME)
  KC_PASS=$([ -n "$c" ] && envof "$c" KC_BOOTSTRAP_ADMIN_PASSWORD)
  c=$(cid "$SVC_LIVEKIT"); LK_KEYS=$([ -n "$c" ] && envof "$c" LIVEKIT_KEYS)
  export KC_USER KC_PASS LK_KEYS BUZZ_STANDIN SVC_KEYCLOAK SVC_LIVEKIT SVC_BUZZ
  out=$(docker exec -i -e KC_USER -e KC_PASS -e LK_KEYS -e BUZZ_STANDIN -e SVC_KEYCLOAK -e SVC_LIVEKIT \
        -e SVC_BUZZ -e PYTHONDONTWRITEBYTECODE=1 "$A" python3 - < "$D/smoke.py" 2>&1); rc=$?
  printf '%s\n' "$out"
  PASS=$((PASS+$(printf '%s\n' "$out" | grep -c '^PASS ')))
  FAIL=$((FAIL+$(printf '%s\n' "$out" | grep -c '^FAIL ')))
  # the probe must reach its last line, so a crash part way can never read as success
  [ "$rc" = 0 ] && printf '%s\n' "$out" | grep -qx 'PROBE-END' || bad "behaviour probe did not finish (exit $rc)"
fi
# 4. the live stack: real Keycloak sign-in, Buzz, and LiveKit (deploy/staging/)
if [ -n "$A" ] && [ -f "$D/.env" ]; then
  PW=$(sed -n 's/^STAGING_PASSWORD=//p' "$D/.env")
  for f in gate_check.py refusal_check.py up_check.py live_check.py meeting_check.py ask_check.py web_check.py; do
    out=$(docker exec -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 "$A" python "deploy/staging/$f" 2>&1); rc=$?
    printf '%s\n' "$out"
    PASS=$((PASS+$(printf '%s\n' "$out" | grep -c '^PASS ')))
    FAIL=$((FAIL+$(printf '%s\n' "$out" | grep -c '^FAIL ')))
    case $f in up_check.py) [ "$rc" = 0 ] && printf '%s\n' "$out" | grep -q ' passed$' || bad "$f did not finish cleanly (exit $rc)";;
      *) [ "$rc" = 0 ] && printf '%s\n' "$out" | grep -qx 'PROBE-END' || bad "$f did not finish (exit $rc)";; esac
  done
else bad "live checks: need the slice container and deploy/.env"; fi
# 5. desktops are a list, a send approved while Buzz is stopped, and one workspace history over them
if [ -n "$A" ] && [ -f "$D/.env" ] && [ -z "$BUZZ_STANDIN" ]; then
  for f in desktop_check.sh outage_check.sh workspace_check.sh; do
    out=$(sh "$D/$f" "$P" 2>&1); rc=$?
    printf '%s\n' "$out"
    PASS=$((PASS+$(printf '%s\n' "$out" | grep -c '^PASS ')))
    FAIL=$((FAIL+$(printf '%s\n' "$out" | grep -c '^FAIL ')))
    [ "$rc" = 0 ] || printf '%s\n' "$out" | grep -q '^FAIL ' || bad "$f did not finish (exit $rc)"
  done
fi
echo "smoke: $PASS passed, $FAIL failed, $SKIP skipped"
[ "$FAIL" = 0 ] && [ "$PASS" -gt 0 ]
