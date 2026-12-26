#!/bin/sh
# Re-run everything: sh run.sh   (needs Python 3.11+, pytest, node, the global node playwright). Writes only under mktemp.
set -e
W=$(cd "$(dirname "$0")" && pwd); R=$(cd "$W/../../.." && pwd); T=$(mktemp -d); mkdir "$T/home"
echo "== old contract against the unchanged mockup"
python3 -B "$W/before_after.py" "$R/bench/r007/w3ebb/master" "$W/orig_sites.json"
echo "== mockup.html equals the spec mockup plus tools/mockup_fix.py"
cp "$R/bench/spec/mockup.html" "$T/m.html"; grep -q "id:i.job,from:'inbox'" "$T/m.html" || python3 -B "$W/master/tools/mockup_fix.py" "$T/m.html"; cmp "$T/m.html" "$W/mockup.html" && echo same
echo "== empty copy, empty HOME, stripped env"
cp -r "$W/master" "$T/master"; env -i HOME="$T/home" PATH="$PATH" sh "$T/master/test.sh"
echo "== drift, with the fixed mockup"
mkdir -p "$T/run/bench/spec"; cp "$R"/bench/spec/* "$T/run/bench/spec/"; cp "$W/mockup.html" "$T/run/bench/spec/"; ln -s "$R/bench/r004" "$T/run/bench/r004"
(cd "$T/master" && AURORA_CLONES=${AURORA_CLONES:-/tmp/claude-0/s/810509977660/bench} AURORA_RUN="$T/run" python3 -B -m pytest -q -p no:cacheprovider tests/test_drift.py tests/test_events.py | tail -5)
echo "== real page"
node "$W/runtime.js" "$W/mockup.html" "$T/ev.json" && python3 -B "$W/runtime_check.py" "$W/master" "$T/ev.json"
