#!/bin/sh
# One command: sh test.sh   (needs Python 3.11+ and pytest). Prints pass counts and breaks caught.
cd "$(dirname "$0")" && exec python3 -B check.py "$@"
