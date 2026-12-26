#!/bin/sh
# sh run.sh  (a few seconds; needs the bench clones and python3)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
python3 build.py
python3 licence_lint.py MASTER.md
echo "## same lint on the round 3 master (E0018)"; SHOW=0 python3 licence_lint.py base_E0018.md
python3 plant.py
python3 ev/matrixlint.py ../../spec/features.json MASTER.md | tail -1
python3 /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix ../../spec/features.json MASTER.md > ev/gapfind.txt; tail -1 ev/gapfind.txt
cat ev/licence_gate.out | grep -E '^##|BLOCK'
