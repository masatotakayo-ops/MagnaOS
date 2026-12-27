#!/bin/sh
# sh build.sh <out>: the E0115 tree, plus E0114's three check files, plus apply.py, plus regenerated designs.
set -e
B=/home/user/MagnaOS/devtank/run1/bench
rm -rf "$1"; mkdir -p "$1"; cp -a $B/r021/wa255/master "$1/master"
find "$1" -name __pycache__ -prune -exec rm -rf {} +; rm -f "$1/master/deploy/.env"
cp $B/r020/wb2e6/master/tests/test_verify_kill.py "$1/master/tests/"
cp $B/r020/wb2e6/master/deploy/verify_kill_check.sh "$1/master/deploy/"
cp $B/r020/wb2e6/master/deploy/staging/verify_kill_check.py "$1/master/deploy/staging/"
cp /home/user/MagnaOS/devtank/run1/bench/r022/we0c1/apply.py "$1/"
cd "$1"; python3 -B apply.py; rm apply.py; cd master
python3 -B tools/make_designs.py; python3 -B tools/make_design_doc.py
find . -name __pycache__ -prune -exec rm -rf {} +
