#!/bin/sh
# sh deploy/restart_check.sh [project]: hold a job on each desktop, take the WHOLE stack down
# (volumes kept), bring it up, and complete the held jobs. Same command on the Mac and in the cloud.
cd "$(dirname "$0")" || exit 1
P=${1:-aurora}
C="docker compose -p $P -f compose.yaml --env-file .env"
PW=$(sed -n 's/^STAGING_PASSWORD=//p' .env)
run() { out=$($C exec -T -e PW="$PW" slice python deploy/staging/live_check.py "$1" 2>&1); printf '%s\n' "$out";
        printf '%s\n' "$out" | grep -qx PROBE-END && ! printf '%s\n' "$out" | grep -q '^FAIL'; }
run hold || exit 1
$C down >/dev/null 2>&1 || exit 1
echo "stack down: $(docker ps -aq --filter "label=com.docker.compose.project=$P" | wc -l | tr -d ' ') containers, volumes kept"
$C up -d --wait --wait-timeout 420 >/dev/null 2>&1 || { $C logs --tail 20; exit 1; }
before=$out
run finish || exit 1
# Outside anchor (E0099): an older copy of the Ledger volume still verifies, so compare with what was
# seen before the stack went down. Same jobs, sends, and relay messages; never fewer entries.
for d in plant finance; do
  b=$(printf '%s\n' "$before" | grep "^BEFORE $d:"); a=$(printf '%s\n' "$out" | grep "^AFTER $d:")
  key() { printf '%s' "${1#*: }" | sed 's/ledger_entries=[0-9]*//'; }
  n() { printf '%s' "$1" | sed 's/.*ledger_entries=\([0-9]*\).*/\1/'; }
  if [ -n "$b" ] && [ "$(key "$b")" = "$(key "$a")" ] && [ "$(n "$a")" -ge "$(n "$b")" ]; then
    echo "PASS  $d matches the counts seen before the stack went down ($(n "$b") then $(n "$a") entries)"
  else echo "FAIL  $d differs from before: '$b' then '$a'"; exit 1; fi
done
