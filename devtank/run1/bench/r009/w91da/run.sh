#!/bin/sh
# probe on both masters, then the whole suite on an empty copy of this one
cd "$(dirname "$0")" || exit 1
echo "== previous master (E0047)"; python3 -B probe.py ../../r008/w7e85/master
echo "== this master"; python3 -B probe.py master
tmp=$(mktemp -d); cp -r master/. "$tmp"; sh "$tmp/test.sh"; rc=$?; rm -rf "$tmp"; exit $rc
