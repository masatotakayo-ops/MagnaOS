#!/bin/sh
# Re-run: sh run.sh  (throwaway PostgreSQL 16 cluster, unix socket only; about 1 minute)
W=$(cd "$(dirname "$0")" && pwd); B=${B:-/tmp/claude-0/s/810509977660/bench/buzz}; P=/usr/lib/postgresql/16/bin
D=$(mktemp -d /tmp/buzzpg.XXXXXX); chown postgres "$D"; cd "$D"
pg() { su postgres -c "$*"; }
pg "$P/initdb -D $D/data -A trust" >/dev/null
pg "$P/pg_ctl -D $D/data -o '-k $D -c listen_addresses=' -l $D/log -w start" >/dev/null
SQL="psql -X -q -h $D -d postgres"
{ echo "buzz commit $(git -c safe.directory=$B -C $B rev-parse --short HEAD)"
  n=0; f=0
  for m in $(ls $B/migrations/*.sql | LC_ALL=C sort); do
    n=$((n+1)); t="-1"; head -1 "$m" | grep -q no-transaction && t=""
    cat "$m" | pg "$SQL -v ON_ERROR_STOP=1 $t -f -" >/dev/null 2>$D/err || { f=$((f+1)); echo "FAIL $(basename $m): $(head -2 $D/err)"; }
  done
  echo "migrations applied=$((n-f)) failed=$f"
  cat "$W/probe.sql" | pg "$SQL" 2>&1
} | tee "$W/buzz_schema_output.txt"
pg "$P/pg_ctl -D $D/data -w stop" >/dev/null; rm -rf "$D"
cd $B && for r in $(cat "$W/refs.txt"); do f=${r%:*}; l=${r##*:}; echo "== $r"; sed -n "${l}p" "$f"; done > "$W/refs.out"
