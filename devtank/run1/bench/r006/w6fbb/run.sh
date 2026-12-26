#!/bin/sh
# Copy of the package only (empty checkout), then with the pinned clones, then the planted breaks.
cd "$(dirname "$0")" || exit 1
T=$(mktemp -d) && cp -r aurora_contracts "$T/" && echo "== empty checkout" && env -u AURORA_BENCH sh "$T/aurora_contracts/run_tests.sh" | tail -5
echo "== with pinned clones" && AURORA_BENCH=${1:-/tmp/claude-0/s/810509977660/bench} sh "$T/aurora_contracts/run_tests.sh" | tail -3
echo "== planted breaks" && python3 -I mutants.py; rm -rf "$T"
