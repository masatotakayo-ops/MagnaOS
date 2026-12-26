#!/bin/sh
# sh run.sh  (python3 3.11+, pytest, rustc; CLONES overrides the clone folder)
W=$(cd "$(dirname "$0")" && pwd); cd "$W" || exit 1
AV=${CLONES:-/tmp/claude-0/s/810509977660/bench}/AgentVerse-OS
T=$(mktemp -d)
python3 -I rs.py "$AV" > "$T/resolve.rs" && rustc --edition 2021 -o "$T/resolve" "$T/resolve.rs" || exit 1
git -C "$AV" rev-parse --short HEAD
for a in old/e0038.py old/e0042.py master/aurora_contracts/adapters/agentverse.py; do
  echo "== probe $a"; python3 -B probe.py master "$a" "$T/resolve"; done
echo "== new tests on the merged E0038 adapter"
cp -r master "$T/old"; cp old/e0038.py "$T/old/aurora_contracts/adapters/agentverse.py"
(cd "$T/old" && python3 -B -m pytest -q -p no:cacheprovider tests/test_agentverse_wire.py | tail -1 | sed 's/ in .*//')
echo "== new tests on the E0042 adapter"
cp old/e0042.py "$T/old/aurora_contracts/adapters/agentverse.py"
(cd "$T/old" && python3 -B -m pytest -q -rf -p no:cacheprovider tests/test_agentverse_wire.py | grep -E '^FAILED|passed' | grep -E 'write_file-.claude/settings.json|passed' | sed 's/ - .*//; s/ in .*//')
echo "== full suite on an empty copy"; cp -r master "$T/new"
(cd "$T/new" && env -u AURORA_CLONES -u AURORA_RUN sh test.sh | grep -E 'tests passed|FAIL|RESULT')
echo "== planted breaks"; python3 -B breaks.py
rm -rf "$T"
