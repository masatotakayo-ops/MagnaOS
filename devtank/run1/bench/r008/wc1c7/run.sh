#!/bin/sh
# Referee: sh run.sh  (about 1 minute). Before and after probe, then the one-command suite on an empty copy.
cd "$(dirname "$0")" || exit 1
echo "== before (E0038 as merged)"; python3 -I -B probe.py "$PWD/base"
echo "== after"; python3 -I -B probe.py "$PWD/master"
T=$(mktemp -d) && cp -r master "$T/m" && sh "$T/m/test.sh" | tail -6; rm -rf "$T"
