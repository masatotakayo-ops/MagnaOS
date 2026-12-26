#!/bin/sh
# sh run.sh [OUTDIR]   about 3 minutes on 4 cores; needs pytest and, for the real NOCA part, the bench clones
set -e
cd "$(dirname "$0")"; O="${1:-$(mktemp -d)}"; export PYTHONDONTWRITEBYTECODE=1
echo "== real NOCA, events only (baseline)"; python3 -m aurora_slice.story "$O/base" --baseline
echo "== real NOCA, Work Ledger"; python3 -m aurora_slice.story "$O/real"; python3 -m aurora_slice.verify "$O/real"
echo "== one byte changed in entry 10"; cp -r "$O/real" "$O/bad"; sed -i '10s/"ts": 0.0/"ts": 1.0/' "$O/bad/ledger.jsonl"; python3 -m aurora_slice.verify "$O/bad" || echo "exit $?"
echo "== tests"; python3 -m pytest -q -s -p no:cacheprovider tests/test_slice_ledger.py 2>&1 | tail -8
echo "== planted missing wrappers"; python3 plant_wrap.py | tail -1
echo "== all tests, empty HOME"; HOME="$(mktemp -d)" python3 -m pytest -q -p no:cacheprovider tests 2>&1 | tail -3
