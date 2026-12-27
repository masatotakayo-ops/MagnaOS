#!/bin/sh
# layout only: the single test server with stand-ins, no Docker
cd "$(dirname "$0")"; VIEWS=wide:1280x800,narrow:360x740 QUICK=1 timeout 280 python3 -B local.py master $PWD/master/deploy/arabic_check.js $PWD/shots_local
