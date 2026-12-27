#!/bin/sh
# Rebuild step 1: E0124 + E0126 (three-way, base r023/w3651 = E0117+E0120). Run from bench/r025/w66c1.
set -u; B=../..; M=master
rm -rf $M; cp -r $B/r024/w55d5/master $M
find $M -name __pycache__ -prune -exec rm -rf {} +
m3(){ git merge-file -L ours -L base -L "$4" "$M/$1" "$2/$1" "$3/$1"; echo "$4 $1 conflicts=$?"; }
for f in aurora_slice/first_run.py aurora_slice/first_run.js deploy/staging/keycloak_setup.py deploy/staging/realm_empty.json tests/test_setup.py; do cp $B/r024/wf9eb/master/$f $M/$f; done
for f in deploy/staging/slice_service.py deploy/staging/model.py deploy/compose.yaml deploy/up.sh; do m3 $f $B/r023/w3651/master $B/r024/wf9eb/master E0126; done
