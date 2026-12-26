#!/bin/sh
# The same sweep without one rule: count what gets out. Run from this folder.
set -e
t=$(mktemp -d); cp -r aurora_contracts aurora_slice crash.py "$t"
sed -i 's/if job.state in ("running", "held") and not there:/if job.state in ("running", "held"):/' "$t/aurora_slice/restore.py"
(cd "$t" && python3 -B crash.py | grep -E "recovered|second message") || true
rm -rf "$t"
