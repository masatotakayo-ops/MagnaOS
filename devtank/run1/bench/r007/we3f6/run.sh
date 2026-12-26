#!/bin/sh
# One command: sh run.sh [RUN_FOLDER] [CLONES]. Applies CHANGES.txt to a temp copy of the r006 master, then tests it.
HERE=$(cd "$(dirname "$0")" && pwd); RUN=${1:-/home/user/MagnaOS/devtank/run1}; CLONES=${2:-/tmp/claude-0/s/810509977660/bench}
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
cp -r "$RUN/bench/r006/w0b7a/master" "$T/m"
grep -E '^(aurora_contracts|tools|tests)/' "$HERE/CHANGES.txt" | while read f rest; do cp "$HERE/master/$f" "$T/m/$f"; done
cd "$T/m" || exit 1
echo "== empty checkout"; sh test.sh | tail -6
echo "== with spec, clones, and browser"; AURORA_RUN="$RUN" AURORA_CLONES="$CLONES" AURORA_BROWSER=1 sh test.sh | tail -3
echo "== planted breaks"; python3 -B tools/mutate.py
