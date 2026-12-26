#!/bin/sh
# sh run.sh : rerun the accepted experiments, rebuild MASTER.md, and check it. Writes run.out.
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
B=/tmp/claude-0/s/810509977660/bench; RUN=$(cd ../../.. && pwd)
{
sh rerun.sh; python3 -B merge.py | sed -n 1p
echo "## matrixlint"; python3 -B ev/matrixlint.py ../../spec/features.json MASTER.md | tail -1
echo "## licence lint"; python3 -B licence_lint.py MASTER.md | tail -1; python3 -B plant.py | tail -1
echo "## gapfind --roots --reuse"; python3 /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix ../../spec/features.json MASTER.md --roots $B,$RUN --reuse ../../reuse | tail -1
echo "## merge check"; python3 -B merge_check.py
echo "## merge check on the previous master (E0022), must fail"; python3 -B merge_check.py base_E0022.md | tail -1
echo "## covered-row chains"; sh proofs.sh | grep -o "ROWS PROVEN.*\|SELFTEST.*\|[0-9]* passed.*"
} > run.out 2>&1
cat run.out
