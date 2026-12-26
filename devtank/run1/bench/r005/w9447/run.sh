#!/bin/sh
# sh run.sh  (under 30 s): before and after linking, on a fresh copy of the E0022 master
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
R=/home/user/MagnaOS/devtank/run1; G=/home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py
F=$R/bench/spec/features.json
rm -rf master && cp -a $R/bench/r004/w40d2 master && rm -rf master/__pycache__
echo "## E0022 master, no links"; python3 plaincheck.py master/MASTER.md
sh link.sh master
echo "## E0022 master, linked"; python3 plaincheck.py master/MASTER.md -v
echo "## all columns (interface and licence citations too)"; python3 plaincheck.py master/MASTER.md --all-columns -v
echo "## selftest"; python3 plaincheck.py --selftest master/MASTER.md
echo "## plain command, typed as in the charter"; (cd master && python3 $G matrix $F MASTER.md | tail -1)
echo "## with --roots and --reuse"; python3 $G matrix $F master/MASTER.md --roots /tmp/claude-0/s/810509977660/bench,$R --reuse $R/bench/reuse | tail -1
echo "## a master that scores 0 covered plain (r003 w0563), no links then linked"
rm -rf old && cp -a $R/bench/r003/w0563 old && rm -rf old/__pycache__
(cd old && python3 $G matrix $F MASTER.md | tail -1); sh link.sh old; (cd old && python3 $G matrix $F MASTER.md | tail -1)
python3 $G matrix $F old/MASTER.md --roots /tmp/claude-0/s/810509977660/bench,$R | tail -1
echo "## other round 4 masters after linking"
for m in wf0b5/master wf96e/master; do rm -rf alt && cp -a $R/bench/r004/$m alt && rm -rf alt/__pycache__; sh link.sh alt >/dev/null; echo "-- $m"; python3 plaincheck.py alt/MASTER.md -v | head -8; done
rm -rf alt
