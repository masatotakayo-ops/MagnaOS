#!/bin/sh
# sh run.sh : empty-HOME contract suite with breaks, then the live real-NOCA approve and deny run.
cd "$(dirname "$0")" && T=$(mktemp -d) && cp -r master "$T/m" && HOME="$T" sh "$T/m/test.sh" && python3 -B master/tools/noca_live.py master
