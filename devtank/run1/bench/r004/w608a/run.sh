#!/bin/sh
# c001 r4: rerun from anywhere. needs toolcheck (stdlib) and, once, pip install --target deps mcp==1.30.0 websockets==15.0.1
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; B=/tmp/claude-0/s/810509977660/bench
python3 -B toolcheck.py > toolcheck.txt; tail -1 toolcheck.txt
python3 -B toolcheck.py --selftest > selftest.txt; tail -1 selftest.txt
[ -d deps/mcp ] || pip install -q --target deps mcp==1.30.0 websockets==15.0.1
PYTHONPATH=deps:$B/freefall/src timeout 60 python3 spike.py 2>&1 | grep -v '^connection' > spike.txt; cat spike.txt
python3 -B build.py | tail -1; python3 -B ev/matrixlint.py ../../spec/features.json MASTER.md | tail -1
