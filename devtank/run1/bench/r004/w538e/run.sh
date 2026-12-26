#!/bin/sh
# sh run.sh  (under 15 s). Rebuilds MASTER.md and checks it.
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
python3 -B build.py
python3 -B liccheck.py MASTER.md; echo "liccheck exit=$?"
python3 -B liccheck.py MASTER.md --selftest
echo "--- previous master (E0018)"; python3 -B liccheck.py ../../r003/w3751/MASTER.md | tail -2 | head -1
python3 -B gate_svc.py | tee ev/gate_noca_services.txt
python3 -B ev/matrixlint.py ../../spec/features.json MASTER.md | tail -5
python3 -B /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix ../../spec/features.json MASTER.md 2>&1 | tail -5
