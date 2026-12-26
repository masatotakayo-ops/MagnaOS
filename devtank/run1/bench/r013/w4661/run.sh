#!/bin/sh
# One command for the restart slot: all tests, the kill sweep, the double kill, and the control. About 7 minutes.
cd "$(dirname "$0")"
export PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1
HOME=$(mktemp -d) python3 -m pytest -q -p no:cacheprovider tests
python3 crash.py
python3 crash.py --double --step 2
sh control.sh
python3 say_after.py
