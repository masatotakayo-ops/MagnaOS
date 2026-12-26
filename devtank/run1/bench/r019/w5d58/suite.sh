#!/bin/sh
# the test files in three parts, each under 300 s:  sh suite.sh a|b|c
cd "$(dirname "$0")/master" || exit 1
case $1 in a) f="tests/test_[a-k]*.py";; b) f="tests/test_[l-r]*.py";; *) f="tests/test_[s-z]*.py";; esac
timeout 290 python3 -B -m pytest -q -p no:cacheprovider $f 2>&1 | tail -25
