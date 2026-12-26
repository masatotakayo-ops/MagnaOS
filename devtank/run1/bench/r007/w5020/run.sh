#!/bin/sh
# Re-run everything from a throwaway copy with an empty HOME and stripped env. About 2 minutes.
set -e
W=$(cd "$(dirname "$0")" && pwd); R=$(cd "$W/../../.." && pwd); T=$(mktemp -d); cp -r "$W/master" "$T/m"
run() { env -i PATH="$PATH" HOME="$T" "$@"; }
echo "== suite"; (cd "$T/m" && run sh test.sh | tail -5)
echo "== planted payload breaks"; run python3 -B "$W/breaks.py" "$T/m"
echo "== E0033 mutants"; run python3 -B "$T/m/tools/mutate.py" | grep -E "events|TOTAL"
echo "== old against new"; (cd "$W" && run python3 -B before_after.py)
echo "== mockup call sites"; run python3 -I "$W/mockcheck.py" "$R/bench/spec/mockup.html" "$W/master/aurora_contracts/data/payloads.json"
echo "== mockup runtime (needs node and playwright)"; node "$W/capture.js" "$R/bench/spec/mockup.html" "$T/c.json" && run python3 -B "$W/runtime.py" "$W/master" "$T/c.json"
