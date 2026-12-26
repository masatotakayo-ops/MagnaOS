# sh second.sh [tests] : the whole slice with the second-shape worker stub swapped in (no slice file changes)
cd "$(dirname "$0")/master" || exit 1; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/swap AURORA_WORKER=stub
[ "$1" = tests ] && { echo "== all tests"; HOME=$(mktemp -d) timeout 500 python3 -m pytest -q -p no:cacheprovider tests 2>&1 | tail -4; }
echo "== sweep.py"; python3 sweep.py | tail -1
for s in clean reject approve; do echo "== crash.py $s"; python3 crash.py --story $s --step 3 --stand-in-signature | grep -E "single kill|double kill|killed"; done
