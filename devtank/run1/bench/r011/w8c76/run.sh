#!/bin/sh
# From an empty copy: the story, the tests, and the planted breaks (about 1 minute).
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d)
cp -r "$H/aurora_slice" "$H/aurora_contracts" "$H/tests" "$H/breaks.py" "$T"; cd "$T"
python3 -B -m aurora_slice; echo "story exit $?"
python3 -B -m pytest -q -p no:cacheprovider tests
python3 -B breaks.py
rm -rf "$T"
