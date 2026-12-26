#!/bin/sh
# From anywhere: sh run.sh  (about 3 minutes). Base behaviour, apply the change to a fresh master copy, test, plant breaks.
W=$(cd "$(dirname "$0")" && pwd); M=$W/../../r012/w9768/master; T=$(mktemp -d); export PYTHONDONTWRITEBYTECODE=1
cp -r "$M" "$T/base"; cp -r "$M" "$T/new"
echo "== master as it is"; (cd "$T/base" && python3 -B "$W/probe_base.py")
python3 -I "$W/edit.py" "$T/new" && cp "$W/patched/tests/test_replan.py" "$W/patched/tests/replan_check.js" "$T/new/tests/"
cd "$T/new" || exit 1
echo "== with the change"; python3 -B "$W/probe_base.py"
echo "== all tests"; HOME=$(mktemp -d) timeout 280 python3 -m pytest -q -p no:cacheprovider tests 2>&1 | tail -3
echo "== planted breaks"; python3 -I "$W/plants.py" "$T/new"
rm -rf "$T"
