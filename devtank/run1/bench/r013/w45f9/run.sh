#!/bin/sh
# sh run.sh   (root on Linux, Python 3 with pytest; about 90 seconds). Works on a copy.
export PYTHONDONTWRITEBYTECODE=1; W=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); cp -r "$W/." "$T"; cd "$T" || exit 1
echo "== new tests";  timeout 100 python3 -m pytest -q -p no:cacheprovider tests/test_hands.py 2>&1 | tail -4
echo "== story, air-gapped story, verify"; python3 -m aurora_slice --ledger "$T/one" | tail -8 | head -2; python3 -m aurora_slice --airgap --ledger "$T/gap" >/dev/null; echo "airgap exit $?"
echo "== CHANGES.txt applied to the leading master, its whole test folder"
M="$T/master"; cp -r "$W/../../r012/w9768/master" "$M"; for f in $(awk '{print $1}' CHANGES.txt); do cp "$f" "$M/$f"; done
(cd "$M" && HOME="$(mktemp -d)" timeout 280 python3 -m pytest -q -p no:cacheprovider tests 2>&1 | tail -4)
echo "== planted breaks"; timeout 250 python3 -B breaks.py
rm -rf "$T"
