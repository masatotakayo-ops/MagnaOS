#!/bin/sh
# Rerun: sh run.sh  (no network; about 2 minutes). Base = E0049 master; change/ and tools_w/edit.py are the whole change.
cd "$(dirname "$0")"; W=$PWD; RUN=$(cd ../../.. && pwd); B=$RUN/bench/r009/w187c/master; T=$(mktemp -d); H=$(mktemp -d)
echo "== new test on the unchanged base (must fail)"
cp -r $B $T/base; cp -r change/spec/. $T/base/spec/; cp change/tests/test_decisions.py $T/base/tests/
(cd $T/base && env -i PATH="$PATH" HOME=$H python3 -B -m pytest -q -p no:cacheprovider tests/test_decisions.py 2>&1 | tail -6)
echo "== apply, regenerate, analyze, plants"
cp -r $B $T/m; cp -r change/spec/. $T/m/spec/; cp change/tests/test_decisions.py $T/m/tests/; python3 -I tools_w/edit.py $T/m
cd $T/m && python3 -B tools/reuse_decision.py $RUN && python3 -B tools/gen.py specs | tail -1
python3 -B tools/analyze.py > spec/analyze.txt; tail -1 spec/analyze.txt; python3 -B tools/plant.py | tail -1
echo "== suite, empty HOME, stripped env"; env -i PATH="$PATH" HOME=$H sh test.sh 2>&1 | tail -3
echo "== drift with clones and run folder"
AURORA_CLONES=/tmp/claude-0/s/810509977660/bench AURORA_RUN=$RUN python3 -B -m pytest -q -p no:cacheprovider tests 2>&1 | tail -4
echo "== planted breaks of the new data (each must fail)"
for k in decision line licence drop; do cp -r $T/m $T/k_$k; (cd $T/k_$k; python3 -I $W/tools_w/plant1.py $k; python3 -B -m pytest -q -p no:cacheprovider tests/test_decisions.py 2>&1 | tail -1 | sed "s/^/$k: /"); done
rm -rf $T $H
