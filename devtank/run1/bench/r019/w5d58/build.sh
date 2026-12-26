#!/bin/sh
# sh build.sh : rebuild master/ from E0105 plus this slot's change (no Docker), about 40 s
set -e
cd "$(dirname "$0")"
R=$(cd ../../r018 && pwd)
rm -rf master; cp -r $R/wec74/master master; find master -name __pycache__ | xargs rm -rf
cp $R/wb4c6/master/tools/detections.py master/tools/
cp test_refusals.py master/tests/
python3 patch.py
python3 edit.py
cd master
python3 -B tools/make_designs.py >/dev/null
python3 -B ../fire.py || true   # one row is traced in a subprocess, so fire.py exits 1
python3 -B tools/make_designs.py >/dev/null
python3 -B tools/make_design_doc.py
