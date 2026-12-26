#!/bin/sh
# One command from an empty copy: sh run.sh        (L3 test in headless Chromium)
# Live: sh run.sh serve                            (needs Python 3.11+, pytest, node with Playwright)
cd "$(dirname "$0")" || exit 1
if [ "$1" = serve ]; then exec python3 -B -m aurora_slice; fi
exec python3 -B -m pytest -q -p no:cacheprovider test_l3.py "$@"
