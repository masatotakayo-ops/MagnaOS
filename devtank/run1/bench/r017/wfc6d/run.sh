#!/bin/sh
# sh run.sh  (about 3 minutes, images present). Green on master/, red with PLANT=badkey, red on the unchanged E0092 stack.
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d)
cp -r "$H/master" "$T/new"; cp -r "$H/../../r016/w4532/master" "$T/old"
rm -f "$T"/new/deploy/.env "$T"/old/deploy/.env
cp "$H/master/deploy/staging/slot4_check.py" "$H/master/deploy/staging/realm.json" "$T/old/deploy/staging/"
one() {  # dir project
  ( cd "$T/$1" && sh deploy/up.sh "$2" >"$T/$2.up" 2>&1 || { tail -20 "$T/$2.up"; exit 1; }
    C="docker compose -p $2 -f deploy/compose.yaml --env-file deploy/.env"
    val() { grep "^$1=" deploy/.env | cut -d= -f2; }
    chk() { $C exec -T -e PW="$(val STAGING_PASSWORD)" -e LIVEKIT_SECRET="$(val LIVEKIT_SECRET)" "$@"; echo "exit $?"; }
    if [ "$1" = new ]; then
      echo "== repaired master"; chk slice python deploy/staging/slot4_check.py
      echo "== planted fault: good token signed with a wrong secret"; chk -e PLANT=badkey slice python deploy/staging/slot4_check.py
      echo "== earlier staging check still passes"; chk slice python deploy/staging/up_check.py
    else echo "== unchanged E0092 master (only the check and the admin user added)"; chk slice python deploy/staging/slot4_check.py; fi )
  docker compose -p "$2" -f "$T/$1/deploy/compose.yaml" --env-file "$T/$1/deploy/.env" down -v >/dev/null 2>&1
}
one new r17c2
one old r17c2old
rm -rf "$T"
