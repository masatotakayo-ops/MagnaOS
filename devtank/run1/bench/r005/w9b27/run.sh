#!/bin/sh
# sh run.sh  (a few seconds). Rebuilds MASTER.md here from the E0022 master and checks it with the charter's plain command.
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
SRC=../../r004/w40d2; G=/home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py; F=../../spec/features.json
cp -r $SRC/ev $SRC/upstream $SRC/licence_lint.py $SRC/plant.py $SRC/base_E0018.md . ; cp $SRC/body.py $SRC/prove.py $SRC/proofs.sh .
python3 absolutize.py $SRC/MASTER.md MASTER.md
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
plain() { python3 $G matrix $F "$1" | tail -1; }
echo "## before (E0022 master)"
echo "in place:       $(plain $SRC/MASTER.md)"
cp $SRC/MASTER.md $T/before.md; echo "matrix alone:   $(plain $T/before.md)"
SHOW=3 python3 refs.py $SRC/MASTER.md
echo "## after"
echo "in place:       $(plain MASTER.md)"
cp MASTER.md $T/after.md; echo "matrix alone:   $(plain $T/after.md)"
python3 $G matrix $F MASTER.md > gapfind.txt
echo "with --roots:   $(python3 $G matrix $F MASTER.md --roots "$(cd ../../.. && pwd)",/tmp/claude-0/s/810509977660/bench --reuse ../../reuse | tee gapfind_roots.txt | tail -1)"
python3 refs.py MASTER.md
echo "## plant: every absolute clone path broken, matrix alone"
sed 's#/810509977660/bench/#/810509977660/nobench/#g' MASTER.md > $T/plant.md; echo "planted:        $(plain $T/plant.md)"
python3 ev/matrixlint.py $F MASTER.md | tail -1
python3 licence_lint.py MASTER.md | tail -1
python3 plant.py | tail -1
python3 absolutize.py MASTER.md $T/twice.md; cmp MASTER.md $T/twice.md && echo "idempotent: yes"
