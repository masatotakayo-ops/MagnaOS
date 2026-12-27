#!/bin/sh
# sh deploy/desktop_check.sh [project]: three desktops at once, then a fourth made in the running
# Keycloak (a group, a person, a role; no code, file, or restart), then four at once.
cd "$(dirname "$0")" || exit 1
P=${1:-aurora}
C="docker compose -p $P -f compose.yaml --env-file .env"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env)
fail=0
run() { out=$($C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/desktop_check.py $1 2>&1)
        printf '%s\n' "$out" | grep -v '^PROBE-END'
        printf '%s\n' "$out" | grep -qx PROBE-END || { echo "FAIL  desktop check $1 did not finish"; fail=1; }
        printf '%s\n' "$out" | grep -q '^FAIL' && fail=1; }
started=$(docker inspect -f '{{.State.StartedAt}}' "$($C ps -q slice)")
run ""
$C exec -T -e PW="$PW" keycloak bash -ec '
  k() { /opt/keycloak/bin/kcadm.sh "$@" --config /tmp/kcadm.config; }
  k config credentials --server http://localhost:8080 --realm master --user "$KC_BOOTSTRAP_ADMIN_USERNAME" --password "$KC_BOOTSTRAP_ADMIN_PASSWORD" >/dev/null 2>&1
  gid=$(k get groups -r aurora -q search=quality -q exact=true --fields id --format csv --noquotes | head -n 1)
  [ -n "$gid" ] || gid=$(k create groups -r aurora -s name=quality -i)
  if [ -z "$(k get users -r aurora -q username=quinn -q exact=true --fields id --format csv --noquotes)" ]; then
    uid=$(k create users -r aurora -s username=quinn -s enabled=true -s emailVerified=true -s email=quinn@example.invalid -s firstName=Quinn -s lastName=Staging -i)
    k set-password -r aurora --userid "$uid" --new-password "$PW"
    k add-roles -r aurora --uusername quinn --rolename Admin
    k update "users/$uid/groups/$gid" -r aurora -s realm=aurora -s userId="$uid" -s groupId="$gid" -n
  fi
  bo=$(k get users -r aurora -q username=bo -q exact=true --fields id --format csv --noquotes)
  k update "users/$bo/groups/$gid" -r aurora -s realm=aurora -s userId="$bo" -s groupId="$gid" -n' >/dev/null || { echo "FAIL  could not make the fourth desktop in Keycloak"; exit 1; }
run fourth
if [ "$(docker inspect -f '{{.State.StartedAt}}' "$($C ps -q slice)")" = "$started" ]; then
  echo "PASS  the slice service was not restarted for the fourth desktop"
else echo "FAIL  the slice service restarted"; fail=1; fi
exit $fail
