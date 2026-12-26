#!/bin/sh
# From an empty copy and an empty HOME: two stories by typed sentences, the tests, the breaks.
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); export HOME=$(mktemp -d) PYTHONUSERBASE=${PYTHONUSERBASE:-$(python3 -m site --user-base)}
cp -r "$H/aurora_slice" "$H/aurora_contracts" "$H/tests" "$H/breaks.py" "$H/breaks_say.py" "$H/without_fix.py" "$H/say_a.txt" "$H/say_b.txt" "$T"; cd "$T"
code() { cat aurora_slice/*.py aurora_contracts/*.py aurora_contracts/adapters/*.py | sha256sum | cut -c1-16; }
for r in "solderco say_a.txt" "delta say_b.txt"; do set -- $r
  echo "== code $(code), story $1"; python3 -B -m aurora_slice.assistant aurora_slice/stories/$1.json $2 $1.outbox; echo "exit $?"; done
echo "== E0065 one-command story"; python3 -B -m aurora_slice | tail -8
python3 -B without_fix.py
python3 -B -m pytest -q -p no:cacheprovider tests
python3 -B breaks.py
python3 -B breaks_say.py
rm -rf "$T" "$HOME"
