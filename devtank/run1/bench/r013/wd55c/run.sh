#!/bin/sh
# sh run.sh   (about 8 minutes; python3 with pytest, node with Playwright). Works on a temp copy of the E0067 master.
W=$(cd "$(dirname "$0")" && pwd); R=$W/../../..; M=$R/bench/r012/w9768/master
T=$(mktemp -d); export PYTHONDONTWRITEBYTECODE=1
cp -r "$M" "$T/base"; cp -r "$M" "$T/new"; cp -r "$W/files/." "$T/new/"
echo "== unchanged master"; (cd "$T/base" && python3 "$W/probe_base.py")
cd "$T/new" || exit 1
echo "== new tests";  python3 -m pytest -q -p no:cacheprovider tests/test_worker_answer.py 2>&1 | tail -3
echo "== real NOCA request shape"; PYTHONPATH=. python3 "$W/real_shape.py" "$R/bench/r012/wac47/tests/noca_injection_record.json"
echo "== all tests, empty HOME"; HOME=$(mktemp -d) timeout 280 python3 -m pytest -q -p no:cacheprovider tests 2>&1 | tail -4
echo "== one command"; python3 -m aurora_slice --ledger "$T/one" | tail -9
echo "== new plants"; python3 "$W/plants.py"
echo "== slice plants (E0067)"; python3 breaks_slice.py
echo "== contract plants on settings and ask"; for c in settings ask; do python3 check.py --only $c 2>&1 | tail -6; done
rm -rf "$T"
