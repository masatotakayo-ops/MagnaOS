#!/bin/sh
# sh run.sh   (python3, pytest, rustc, openssl; CLONES overrides the clone folder)
W=$(cd "$(dirname "$0")" && pwd)
AV=${CLONES:-/tmp/claude-0/s/810509977660/bench}/AgentVerse-OS
T=$(mktemp -d); cp -r "$W/master" "$T/empty"; cp -r "$W/old" "$T/old"
echo "== suite, empty checkout"; (cd "$T/empty" && env -u AURORA_CLONES -u AURORA_RUN sh test.sh | tail -1 | sed 's/ in .*//')
echo "== old adapter, new tests"; (cd "$T/old" && sh test.sh -rf tests/test_front_http.py | grep -E '^FAILED|passed' | sed 's/ - .*//; s/ in [0-9.]*s//')
echo "== route table equals pinned source"; python3 -I "$W/routes.py" "$AV" | cmp - "$W/master/tests/cloudd_routes.json" && echo same
python3 -I "$W/rs.py" "$AV" > "$T/resolve.rs" && rustc --edition 2021 -o "$T/resolve" "$T/resolve.rs"
echo "== socket demo, NEW adapter"; python3 -B "$W/demo.py" "$T/empty" "$T/resolve"
echo "== socket demo, OLD adapter (E0033), same front and transport"; python3 -B "$W/demo.py" "$T/old" "$T/resolve"
echo "== openssl cross-check"; python3 -B "$W/openssl_check.py" "$T/empty"
echo "== planted breaks"; python3 -B "$W/breaks.py" "$T/empty"
rm -rf "$T"
