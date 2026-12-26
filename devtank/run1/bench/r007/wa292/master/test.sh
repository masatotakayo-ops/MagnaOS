#!/bin/sh
# One command: sh test.sh   (needs python3 and pytest)
cd "$(dirname "$0")" && exec python3 -B -m pytest -q -p no:cacheprovider -rs tests "$@"
