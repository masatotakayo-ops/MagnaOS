#!/bin/sh
# Rerun: sh probe.sh   (stdlib python; under 1 minute). OLD = leading master E0047, NEW = ./master
cd "$(dirname "$0")"; O=../../r008/w7e85/master; T=$(mktemp -d)
echo "== analyze on E0047 specs (final rules)"; python3 -B master/tools/analyze.py $O/specs --matrix $O/spec/matrix.md | tee analyze_before.txt | tail -n 15 | cut -c1-90
echo "== independent greps on E0047: plans naming gate or front; tasks mentioning voice"
grep -lE 'aurora_contracts\.(gate|front)' $O/specs/*/plan.md | wc -l; grep -li voice.*text $O/specs/*/tasks.md | wc -l
echo "== E0047 generator run"; cp -r $O $T/old; python3 -B $T/old/tools/gen.py $T/out 2>&1 | tail -n 1
echo "== new: analyze"; python3 -B master/tools/analyze.py | tee analyze_after.txt | tail -n 1
echo "== new: plants"; python3 -B master/tools/plant.py | tee plants.txt | tail -n 1
echo "== new: generator equals specs"; python3 -B master/tools/gen.py $T/new >/dev/null && diff -r $T/new master/specs && echo identical
rm -rf $T
