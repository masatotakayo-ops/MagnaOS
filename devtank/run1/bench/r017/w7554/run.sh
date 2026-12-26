#!/bin/sh
# sh run.sh: copy master/, start the real staging stack (project r17c004), run the old check, then the
# two-desktop check TWICE on the same stack, look at health and the Ledger files, tear everything down.
W=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); cp -r "$W/master/." "$T"; cd "$T" || exit 1
C="docker compose -p r17c004 -f deploy/compose.yaml --env-file deploy/.env"
trap '$C down -v >/dev/null 2>&1; rm -rf "$T"' EXIT
sh deploy/up.sh r17c004 >up.log 2>&1 || { tail -30 up.log; $C logs slice | tail -30; exit 1; }
tail -8 up.log
PW=$(grep STAGING deploy/.env | cut -d= -f2)
run() { $C exec -T -e PW="$PW" slice python "deploy/staging/$1"; echo "$1 exit $?"; }
echo "== old staging check (E0092)"; run up_check.py
echo "== two desktops, first pass";  run two_desktops_check.py
echo "== two desktops, second pass, same stack"; run two_desktops_check.py
echo "== health after the runs"; $C exec -T slice python deploy/staging/slice_service.py health; echo "health exit $?"
$C ps --format '{{.Service}} {{.Health}}'
