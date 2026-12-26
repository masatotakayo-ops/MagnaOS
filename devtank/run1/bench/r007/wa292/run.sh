#!/bin/sh
# Referee: sh run.sh   (about 1 minute). Empty copy, then with clones and the run folder, then planted breaks.
cd "$(dirname "$0")" || exit 1
CLONES=${CLONES:-/tmp/claude-0/s/810509977660/bench}; RUN=${RUN:-$(cd ../../.. && pwd)}
T=$(mktemp -d) && cp -r master "$T/m" && echo "== empty copy" && sh "$T/m/test.sh" | tail -6; rm -rf "$T"
echo "== with clones and mockup" && AURORA_CLONES=$CLONES AURORA_RUN=$RUN sh master/test.sh | tail -4
echo "== planted breaks" && python3 -B master/tools/mutate.py
