#!/bin/sh
# One command, from any copy of this folder next to bench/r011/w389f. About 1 minute.
cd "$(dirname "$0")" || exit 1
W=$(mktemp -d); E=../../r011/w389f
cp -r $E/aurora_contracts $E/aurora_slice $E/mockup.html $E/test_l3.py $W/
echo "== before: E0064 server"; cp before.py $W/; (cd $W && python3 -B before.py)
python3 -B -I edit.py $W || exit 1
cp new/aurora_slice/mockrealm.py $W/aurora_slice/; cp new/test_front_gate.py $W/
echo "== after: gate test"; (cd $W && python3 -B -m pytest -q -s -p no:cacheprovider test_front_gate.py) || exit 1
echo "== after: L3 browser story, signed in"; (cd $W && python3 -B -m pytest -q -p no:cacheprovider test_l3.py) || exit 1
echo "== planted breaks"; python3 -B plant.py $W || exit 1
rm -rf $W
