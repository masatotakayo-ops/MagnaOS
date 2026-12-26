#!/bin/sh
# A few seconds, Python 3 only. Regenerates specs with the patched gen.py and tests them.
cd "$(dirname "$0")/../../.." || exit 1
W=bench/r007/wfab7; M=bench/r005/w3887/MASTER.md
rm -rf $W/specs
python3 -I $W/gen.py $M $W/specs && python3 -I $W/l3check.py $W/specs --matrix $M && python3 -I $W/test_reuse.py $M && python3 -I bench/r006/w8fc9/plant.py $W/specs $M
