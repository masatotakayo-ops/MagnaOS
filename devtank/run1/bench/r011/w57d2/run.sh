#!/bin/sh
# One command: sh run.sh  (Python 3.11+ and pytest). Works from a copy of this folder alone.
cd "$(dirname "$0")" || exit 1
python3 -B -m pytest -q -p no:cacheprovider tests && python3 -B -m aurora_slice.demo && python3 -B -m aurora_slice.demo deny && python3 -B breaks_mocks.py
