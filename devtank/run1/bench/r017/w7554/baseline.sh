#!/bin/sh
# Unchanged E0086 slice + E0092 staging stack: can two desktops have jobs at once?
W=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); cp -r "$W/base/." "$T"; cp "$W/baseline.py" "$T/deploy/staging/"
cd "$T" && sh deploy/up.sh r17c004b >"$W/baseline_up.log" 2>&1 || { tail -20 "$W/baseline_up.log"; }
C="docker compose -p r17c004b -f deploy/compose.yaml --env-file deploy/.env"
$C exec -T -e PW=$(grep STAGING deploy/.env | cut -d= -f2) slice python deploy/staging/baseline.py
$C down -v >/dev/null 2>&1; rm -rf "$T"
