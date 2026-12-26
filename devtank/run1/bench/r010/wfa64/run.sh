#!/bin/sh
# sh run.sh : in fresh temp copies, (1) the new test on unpatched E0054 (expect fail),
# (2) E0054 patched, whole suite with breaks, empty HOME, (3) E0053+E0054 merge patched, same.
W=$(cd "$(dirname "$0")" && pwd); B=$(dirname "$(dirname "$W")"); T=$(mktemp -d); H=$(mktemp -d)
cp -r "$B/r009/w35ac/master" "$T/ctl"; cp -r "$B/r009/w35ac/master" "$T/e54"; cp -r "$W/merged" "$T/both"
cp "$W/test_source.py" "$T/ctl/tests/"
echo "== 1 unpatched E0054"; (cd "$T/ctl" && HOME=$H python3 -B -m pytest -q -p no:cacheprovider tests/test_source.py 2>&1 | tail -8)
for m in e54 both; do
  echo "== patched $m"; python3 -B "$W/apply.py" "$T/$m" && (cd "$T/$m" && HOME=$H sh test.sh 2>&1 | tail -30)
done
