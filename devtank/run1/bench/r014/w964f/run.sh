#!/bin/sh
# sh run.sh  (about 4 minutes): rebuild from the E0074 master, control, tests, plants, kill sweep
cd "$(dirname "$0")" || exit 1
B=$(cd ../../r013/w50d3/master && pwd); T=$(mktemp -d); export PYTHONDONTWRITEBYTECODE=1
cp -r "$B" "$T/m"; python3 edit.py "$T/m" && cp test_budget.py "$T/m/tests/"
echo "== control, unchanged base";  HOME=$(mktemp -d) python3 control.py "$B"
echo "== control, changed copy";    HOME=$(mktemp -d) python3 control.py "$T/m"
echo "== planted breaks";           python3 plants.py "$T/m"
echo "== kill sweep, budget story"; python3 sweep_budget.py "$T/m"
echo "== contract plants on job.py (check.py --only job)"; (cd "$T/m" && python3 -B check.py --only job 2>&1 | tail -6)
echo "== all tests, empty HOME";    (cd "$T/m" && env -i PATH="$PATH" HOME="$(mktemp -d)" ${PLAYWRIGHT_BROWSERS_PATH:+PLAYWRIGHT_BROWSERS_PATH="$PLAYWRIGHT_BROWSERS_PATH"} ${NODE_PATH:+NODE_PATH="$NODE_PATH"} timeout 280 python3 -B -m pytest -q -p no:cacheprovider tests 2>&1 | tail -12)
echo "== story, default budgets";   (cd "$T/m" && python3 -m aurora_slice | grep -E "approve the send|J1 is|LEDGER")
rm -rf "$T"
