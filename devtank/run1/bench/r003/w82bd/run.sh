#!/bin/sh
# sh bench/r003/w82bd/run.sh  (a few seconds; rustc only, no crates)
set -eu
W=$(cd "$(dirname "$0")" && pwd); mkdir -p "$W/out"; T=$(mktemp -d); cp "$W/aurora_buzz.rs" "$W/tests.rs" "$T/"
{ git -C /tmp/claude-0/s/810509977660/bench/buzz log -1 --format='buzz %h'; python3 -I "$W/extract.py" "$T/buzz_extract.rs"
  rustc --edition 2021 -A warnings -o "$T/t" "$T/tests.rs" && "$T/t"
  grep -n 'TM.pick.length<9\|of <b class="mono">9</b> picked' "$W/../../spec/mockup.html" | cut -c1-60; } > "$W/out/result.txt" 2>&1 || { cat "$W/out/result.txt"; exit 1; }
cp "$T/buzz_extract.rs" "$W/out/"; rm -rf "$T"; cat "$W/out/result.txt"
