#!/bin/sh
# One command from an empty checkout. Needs Python 3 and pytest. Prints pass counts.
# Set AURORA_BENCH to the folder of pinned clones to also run the source pin checks.
cd "$(dirname "$0")" && PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -rs -p no:cacheprovider "$@"
