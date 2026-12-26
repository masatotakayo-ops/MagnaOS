#!/bin/sh
# sh run.sh  (about 25 s, offline: registry answers are cached in licences.json; refresh with: python3 fetch.py BENCH)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
B=/tmp/claude-0/s/810509977660/bench; BASE=../../r004/w40d2
python3 scan.py $B > run.out; grep -E '^## (distinct|cross|gate|if|Buzz)|^  (BLOCK|DUTY  buzz-voice)' run.out
python3 plant.py $B > plant.out; tail -1 plant.out
python3 master.py $BASE/MASTER.md MASTER.md
# lint in a throwaway copy of the base folder, so its ev/ and upstream/ paths resolve
T=../.lint.$$; mkdir $T; cp -r $BASE/ev $BASE/upstream $BASE/licence_lint.py $T/; cp MASTER.md $T/
python3 $T/licence_lint.py $T/MASTER.md | tail -4; python3 $BASE/ev/matrixlint.py ../../spec/features.json $T/MASTER.md | tail -1
python3 /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix ../../spec/features.json $T/MASTER.md --roots $B,/home/user/MagnaOS/devtank/run1 --reuse ../../reuse | tail -1
rm -rf $T
