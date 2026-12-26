#!/bin/sh
# One command: sh run.sh  (about 2 minutes). Probe before and after, then the full suite with planted breaks.
cd "$(dirname "$0")" || exit 1
B=../../r008/w7e85/master
echo "== E0047 master"; python3 -B probe.py $B | tail -10
echo "== this master";  python3 -B probe.py master
exec sh master/test.sh
