#!/bin/sh
# sh run.sh : probe on E0053 and on the patched copy, then the suite on the patched copy.
set -e
W=$(cd "$(dirname "$0")" && pwd); R=$(cd "$W/../../.." && pwd); T=$(mktemp -d)
cp -r "$R/bench/r009/w91da/master" "$T/m"; find "$T/m" -name __pycache__ -exec rm -rf {} +
echo "== E0053 master"; python3 -I -B "$W/probe.py" "$T/m"
python3 -I -B "$W/edit.py" "$T/m"
echo "== patched"; python3 -I -B "$W/probe.py" "$T/m"
echo "== suite, empty HOME"; HOME="$T" PYTHONUSERBASE="$(python3 -m site --user-base)" sh "$T/m/test.sh" || true
echo "== drift"; (cd "$T/m" && AURORA_CLONES=/tmp/claude-0/s/810509977660/bench AURORA_RUN="$R" python3 -B -m pytest -q -p no:cacheprovider tests | tail -3)
rm -rf "$T"
