#!/bin/sh
# Rebuild step 3: E0127 (lock repairs only) then E0129 (settings). Three-way, base E0117.
set -u; B=../..; M=master; A=$B/r022/we0c1/master
m3(){ git merge-file -L ours -L base -L "$2" "$M/$1" "$A/$1" "$B/r024/$3/master/$1"; echo "$2 $1 conflicts=$?"; }
case $1 in
 e0127) for f in aurora_slice/restore.py aurora_slice/workspace.py; do m3 $f E0127 w327e; done;;
 e0129) for f in aurora_slice/settings_api.py aurora_slice/settings_screen.js tests/test_settings_api.py; do cp $B/r024/w79f5/master/$f $M/$f; done
   for f in aurora_contracts/settings.py aurora_slice/model.py deploy/staging/slice_service.py deploy/staging/model.py tests/test_settings.py; do m3 $f E0129 w79f5; done;;
esac
