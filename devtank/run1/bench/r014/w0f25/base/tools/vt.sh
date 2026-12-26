#!/bin/sh
# adapter: E0062's tamper suite -> E0063's verify command. $1 ledger file, $2 signed head, $3 ledger.pub
d=$(mktemp -d); cp "$1" $d/ledger.jsonl; cp "$2" $d/head.json; cp "$3" $d/ledger.pub
cp "$(dirname "$2")/state.json" $d/ 
python3 -B -m aurora_slice.verify $d >/dev/null 2>&1; r=$?; rm -rf $d; exit $r
