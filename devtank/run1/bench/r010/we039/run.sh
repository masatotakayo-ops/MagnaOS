#!/bin/sh
# Rebuilds the trial merge and the repaired copy, then runs everything (about 5 minutes).
W=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); R=$W/../../r009
sh "$W/trial_union.sh" wf539 "$T/m" >/dev/null; rm -rf "$T/m/.git"
cp -a "$T/m" "$T/fix"; python3 -B "$W/change/apply.py" "$T/fix"
for m in "$T/m" "$T/fix" "$R/w91da/master" "$R/wf539/master"; do echo "## $m"; (cd "$W" && AURORA_MASTER=$m python3 -B -m pytest -q -p no:cacheprovider --rootdir=. acceptance_test.py | tail -10); done
(cd "$T/fix" && sh test.sh | tail -3)
export NOCA_PY=${NOCA_PY:-/tmp/claude-0/s/810509977660/scratchpad/noca-venv/bin/python} NOCA_SRC=/tmp/claude-0/s/810509977660/bench/NOCA/agent/src
(cd "$T/fix" && "$NOCA_PY" -B "$W/live_pause.py" "$T/fix")
rm -rf "$T"
