#!/bin/sh
# about 2 s; python3 only, reads the shared clones
cd "$(dirname "$0")"; R=../../..
python3 -B anchorcheck.py anchors
python3 -B anchorcheck.py matrix $R/bench/r001/w961d/matrix.md
python3 -B anchorcheck.py matrix matrix.md
