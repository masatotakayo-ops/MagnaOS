#!/bin/sh
# From anywhere. Regenerates specs, checks them, plants defects. A few seconds.
cd "$(dirname "$0")/../../.." || exit 1
W=bench/r006/w8fc9; M=bench/r005/w3887/MASTER.md
rm -rf $W/specs
python3 -I $W/gen.py $M $W/specs
python3 -I $W/l3check.py $W/specs --matrix $M
python3 -I $W/plant.py $W/specs $M
