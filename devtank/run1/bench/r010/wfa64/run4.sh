#!/bin/sh
# sh run4.sh : the E0053+E0054 merge, patched, plus one test line registering the new channel.
W=$(cd "$(dirname "$0")" && pwd); H=$(mktemp -d)
echo "== 4 patched merge plus one test line: register the new channel as a workspace place"
T3=$(mktemp -d); cp -r "$W/merged" "$T3/m"; python3 -B "$W/apply.py" "$T3/m"
python3 - "$T3/m/tests/test_adapters.py" <<'P'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); t = p.read_text()
old = "    ad, sent = make(A.Buzz, ledger)\n    plan = plan_group([boss, bot]"
assert t.count(old) == 1
p.write_text(t.replace(old, '    ad, sent = make(A.Buzz, ledger, places={ch: perm.Place("plant")})\n    plan = plan_group([boss, bot]'))
P
(cd "$T3/m" && HOME=$H sh test.sh 2>&1 | tail -30)
