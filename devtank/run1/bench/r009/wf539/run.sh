#!/bin/sh
# About 4 minutes. Needs a Python with NOCA's requirements (NOCA_PY) and pytest for python3.
cd "$(dirname "$0")"
export NOCA_PY=${NOCA_PY:-/tmp/claude-0/s/810509977660/scratchpad/noca-venv/bin/python}
export AURORA_CLONES=${AURORA_CLONES:-/tmp/claude-0/s/810509977660/bench} AURORA_RUN=/home/user/MagnaOS/devtank/run1
export NOCA_SRC=$AURORA_CLONES/NOCA/agent/src
T=$(mktemp -d); cp -r master "$T/m"
echo "== before: E0047 master"; "$NOCA_PY" -B probe_resume.py "$AURORA_RUN/bench/r008/w7e85/master" master/tools
echo "== after: one command on a copy"; sh "$T/m/test.sh" | tail -3
echo "== real NOCA worker, held then approved"; (cd "$T/m" && python3 -B -m pytest -q -p no:cacheprovider tests/test_drift.py | tail -3)
rm -rf "$T"
