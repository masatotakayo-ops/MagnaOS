#!/bin/sh
# sh run.sh  (a few seconds; needs the bench clones, python3, node 22)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
sh open_ide.sh
python3 contract.py
python3 test_contract.py | tail -1
(cd ../../r003/w0563 && python3 plant.py) | awk '{c[$1]++} END {printf "round 3 proof: caught=%d missed=%d\n", c["caught"], c["missed"]}'
python3 build.py && python3 licence_lint.py MASTER.md | tail -1
python3 plant.py | tail -1
python3 ev/matrixlint.py ../../spec/features.json MASTER.md | tail -1
python3 /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix ../../spec/features.json MASTER.md --roots /tmp/claude-0/s/810509977660/bench,/home/user/MagnaOS/devtank/run1 --reuse ../../reuse | tail -1
