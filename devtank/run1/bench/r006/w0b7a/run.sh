#!/bin/sh
# Referee: sh run.sh   (about 30 s). CLONES and RUN may be overridden.
cd "$(dirname "$0")/master" || exit 1
CLONES=${CLONES:-/tmp/claude-0/s/810509977660/bench}; RUN=${RUN:-$(cd ../../../.. && pwd)}
sh test.sh && AURORA_CLONES=$CLONES AURORA_RUN=$RUN sh test.sh && python3 -B tools/mutate.py
