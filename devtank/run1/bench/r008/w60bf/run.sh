#!/bin/sh
# sh run.sh   (python3 3.11+, pytest, openssl; about 1 minute)
W=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d); cp -r "$W/master" "$T/empty"
(cd "$T/empty" && env -u AURORA_CLONES -u AURORA_RUN sh test.sh | grep -E '^identity|tests passed|RESULT|FAIL')
rm -rf "$T"
python3 -B "$W/old.py"
python3 -B "$W/openssl_check.py"
