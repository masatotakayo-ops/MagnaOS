#!/bin/sh
# usage: sh run.sh   (python3 and pytest only; takes a few seconds)
cd "$(dirname "$0")" || exit 1
export PYTHONDONTWRITEBYTECODE=1
P="python3 -m pytest -p no:cacheprovider"
echo "== new constitution"; AURORA_REPO=${AURORA_REPO:-/home/user/MagnaOS} $P -q aurora_contracts
echo "== empty checkout copy"; t=$(mktemp -d); cp -r aurora_contracts "$t"; (cd "$t" && $P -q aurora_contracts); rm -rf "$t"
echo "== old constitution (must fail)"; python3 -c 'from aurora_contracts import constitution as c; from pathlib import Path; b=c.check(Path("constitution.old.md").read_text(), pin=False); print(len(b), b)'
AURORA_CONSTITUTION=$PWD/constitution.old.md $P -q aurora_contracts -k keeps_contract | tail -1
