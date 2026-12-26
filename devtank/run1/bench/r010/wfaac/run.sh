#!/bin/sh
# about 1 minute. "sh run.sh full" also runs the planted breaks (about 8 minutes on the shared 4-core machine).
cd "$(dirname "$0")" || exit 1
tmp=$(mktemp -d); cp -r ../../r009/w91da/master/. "$tmp"; python3 -B apply.py "$tmp" || exit 1
echo "== E0053 master"; python3 -B probe.py ../../r009/w91da/master
echo "== repaired"; python3 -B probe.py "$tmp"
if [ "$1" = full ]; then CHECK_JOBS=3 sh "$tmp/test.sh"; else (cd "$tmp" && python3 -B -m pytest -q -p no:cacheprovider tests | tail -3); fi
rc=$?; rm -rf "$tmp"; exit $rc
