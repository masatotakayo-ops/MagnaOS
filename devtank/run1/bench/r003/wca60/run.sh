#!/bin/sh
# about 30 s; needs the bench clones, python3, rustc, bash. Writes only under this folder and a temp dir.
cd "$(dirname "$0")" && python3 -B chains.py > out/chains.txt && python3 -B run_bits.py > out/run_bits.txt 2>/dev/null && cat out/chains.txt out/run_bits.txt
