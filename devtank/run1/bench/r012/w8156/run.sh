#!/bin/sh
# From an empty copy with an empty HOME: story, all slice tests, E0065's breaks, then each guard off.
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d)
cp -r "$H/aurora_slice" "$H/aurora_contracts" "$H/tests" "$H/breaks.py" "$H/plants.py" "$T"; cd "$T"
export HOME="$T" AURORA_CLONES="${AURORA_CLONES:-/tmp/claude-0/s/810509977660/bench}"
python3 -B -m aurora_slice; echo "story exit $?"
PYTHONPATH="$T:$(python3 -c 'import pytest,os;print(os.path.dirname(os.path.dirname(pytest.__file__)))')"; export PYTHONPATH
python3 -B -m pytest -q -p no:cacheprovider tests
python3 -B breaks.py | tail -3
python3 -B plants.py
rm -rf "$T"
