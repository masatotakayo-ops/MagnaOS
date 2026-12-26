#!/bin/sh
# From an empty copy: baseline on the unchanged slice, story, tests, planted breaks (about 1 minute).
# The real-NOCA run (live_injection.py, about 1 minute) needs the bench clone and noca-venv and is skipped without them.
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d)
cp -r "$H/aurora_slice" "$H/aurora_contracts" "$H/tests" "$H/breaks.py" "$H/probe_base.py" "$H/live_injection.py" "$H/core.py.orig" "$T"; cd "$T"
echo "== unchanged slice"; mkdir -p base && cp -r aurora_slice aurora_contracts base && cp core.py.orig base/aurora_slice/core.py
python3 -B probe_base.py "$T/base"
echo "== repaired"; python3 -B -m aurora_slice; echo "story exit $?"
python3 -B -m pytest -q -p no:cacheprovider tests
python3 -B breaks.py
if [ -x /tmp/claude-0/s/810509977660/scratchpad/noca-venv/bin/python ]; then timeout 250 python3 -B live_injection.py; echo "live exit $?"; else echo "live NOCA not run here"; fi
rm -rf "$T"
