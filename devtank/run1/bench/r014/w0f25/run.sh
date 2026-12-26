#!/bin/sh
# sh run.sh [breaks]   from a temp copy of the E0074 master plus the files in CHANGES.txt (about 4 min; 6 more with breaks)
H=$(cd "$(dirname "$0")" && pwd); export PYTHONDONTWRITEBYTECODE=1; T=$(mktemp -d)
cp -r "$H/../../r013/w50d3/master" "$T/base"; cp -r "$T/base" "$T/c"; find "$T" -name __pycache__ -exec rm -rf {} +
mkdir -p "$T/c/tests/swap"
sed 's/ .*//' "$H/CHANGES.txt" | while read f; do cp "$H/master/$f" "$T/c/$f"; done
cp "$H"/master/tests/worker_rules.py "$H"/master/tests/stub_worker.py "$H"/master/tests/test_worker_port.py "$T/base/tests/"
P="python3 -m pytest -q -p no:cacheprovider"
echo "== BASELINE: new tests on the unchanged master (6 failures expected)"; (cd "$T/base" && $P tests/test_worker_port.py --tb=no 2>&1 | grep -E "FAILED|passed|failed")
cd "$T/c" || exit 1
echo "== changed: worker port tests";            $P tests/test_worker_port.py 2>&1 | tail -3
echo "== changed: all tests, stand-in worker";   HOME=$(mktemp -d) timeout 280 $P tests 2>&1 | tail -3
echo "== changed: all tests, second-shape stub"; HOME=$(mktemp -d) PYTHONPATH=tests/swap AURORA_WORKER=stub timeout 280 $P tests 2>&1 | tail -3
echo "== kill sweep, stand-in";                  python3 sweep.py | tail -1
echo "== kill sweep, second stub";               PYTHONPATH=tests/swap AURORA_WORKER=stub python3 sweep.py | tail -1
echo "== story, second stub";                    PYTHONPATH=tests/swap AURORA_WORKER=stub python3 -m aurora_slice --ledger "$T/s" | tail -12
[ "$1" = breaks ] && { echo "== planted breaks"; python3 breaks_slice.py; }
rm -rf "$T"
