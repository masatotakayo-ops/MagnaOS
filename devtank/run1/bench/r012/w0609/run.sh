#!/bin/sh
# From a throwaway copy, empty HOME, stripped env (about 20 seconds; python3 with pytest).
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); mkdir "$T/home"
cp -r "$H/aurora_slice" "$H/aurora_contracts" "$H/tests" "$H/control.py" "$H/breaks.py" "$T"; cd "$T"
PY=$(command -v python3); SITE=$($PY -c 'import os,pytest;print(os.path.dirname(os.path.dirname(pytest.__file__)))')
E="env -i HOME=$T/home PATH=/usr/bin:/bin PYTHONPATH=$SITE"
echo "== control on the base"; $E $PY -B control.py
echo "== story"; $E $PY -B -m aurora_slice.airgap; echo "story exit $?"
echo "== same story in a network namespace with no interface but loopback"
if unshare -rn true 2>/dev/null; then $E unshare -rn $PY -B -m aurora_slice.airgap; echo "story exit $?"; else echo "unshare not available: not run here"; fi
echo "== tests"; $E $PY -B -m pytest -q -p no:cacheprovider tests
echo "== breaks"; $E $PY -B breaks.py
rm -rf "$T"
