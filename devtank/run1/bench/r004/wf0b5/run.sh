#!/bin/sh
# sh run.sh  (under 60 s): rebuild master/MASTER.md, rerun the desk experiment, the 8-row re-check, lint, and gapfind.
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
python3 patch.py && sh desk.sh > /dev/null && cp out/desk.txt master/ev/desk.txt
{ echo "== before (E0018 master)"; python3 master/r4/sample.py ../../r003/w3751/MASTER.md; echo "exit=$?"; echo "== after"; python3 master/r4/sample.py; echo "exit=$?"; echo "== planted: every line shifted by 40"; python3 master/r4/sample.py master/MASTER.md --plant; echo "exit=$?"; } > master/ev/sample.txt
grep 'rows failed' master/ev/sample.txt; grep 'session.created\|ACCEPT\|REFUSE' master/ev/desk.txt
python3 master/ev/matrixlint.py ../../spec/features.json master/MASTER.md | tail -1
python3 /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix ../../spec/features.json master/MASTER.md | tail -1
