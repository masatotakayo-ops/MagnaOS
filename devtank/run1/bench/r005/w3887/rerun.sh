#!/bin/sh
# Re-run the four accepted experiments (E0019, E0021, E0023, E0024) on a scratch mirror; outputs go to ev/r5/.
cd "$(dirname "$0")"; W=$PWD; RUN=$(cd ../../.. && pwd); B=/tmp/claude-0/s/810509977660/bench
export PYTHONDONTWRITEBYTECODE=1
T=$(mktemp -d); mkdir -p $T/run1/bench/r004; ln -s $RUN/bench/spec $T/run1/bench/spec
for d in w608a wf96e w395c wf0b5; do cp -r $RUN/bench/r004/$d $T/run1/bench/r004/$d; done
M=$T/run1/bench/r004
( cd $M/w608a; python3 -B toolcheck.py > $W/ev/r5/toolcheck.txt; python3 -B toolcheck.py --selftest > $W/ev/r5/toolcheck_self.txt
  PYTHONPATH=deps:$B/freefall/src timeout 60 python3 -B spike.py 2>&1 | grep -v '^connection' > $W/ev/r5/spike.txt )
( cd $M/wf96e; python3 -B check.py > $W/ev/r5/settings_check.txt; sh selftest.sh > $W/ev/r5/settings_self.txt )
sh $M/w395c/run.sh > $W/ev/r5/desk_probe.txt
sh $M/wf0b5/desk.sh > /dev/null; cp $M/wf0b5/out/desk.txt $W/ev/r5/desk.txt
if [ -f MASTER.md ]; then
  mkdir -p $M/wf0b5/master/r4; cp MASTER.md $M/wf0b5/master/MASTER.md
  python3 -B $M/wf0b5/master/r4/sample.py $M/wf0b5/master/MASTER.md > ev/r5/sample.txt; echo "exit=$?" >> ev/r5/sample.txt
fi
rm -rf $T
