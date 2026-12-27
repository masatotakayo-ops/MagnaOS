#!/bin/sh
# One command from an empty copy: sh run.sh   (nobreaks: about 15 minutes; quick: no tests, no breaks, about 7)
# Story only:                     python3 -m aurora_slice [--story aurora_slice/config/story2.json]
cd "$(dirname "$0")" || exit 1
H=$(pwd); T=$(mktemp -d); cp -r . "$T/c"; cd "$T/c"; export PYTHONDONTWRITEBYTECODE=1
echo "== L1 L2 L4: story one";  python3 -m aurora_slice --ledger "$T/one"; echo "exit $?"
echo "== second story, no code change"; python3 -m aurora_slice --story aurora_slice/config/story2.json --ledger "$T/two"; echo "exit $?"
echo "== story one, air-gapped"; python3 -m aurora_slice --airgap --ledger "$T/gap"; echo "exit $?"
echo "== verify command"; python3 -m aurora_slice.verify "$T/one"; sed -i '12s/"actor": "/"actor": "x/' "$T/one/ledger.jsonl"; python3 -m aurora_slice.verify "$T/one"; echo "exit $? (1 expected)"
echo "== tamper suite (E0062)"; python3 -m aurora_slice --ledger "$T/tam" >/dev/null; python3 tools/ledger_tamper.py "$T/tam/ledger.jsonl" "$T/tam/head.json" "sh tools/vt.sh {ledger} {head} $T/tam/ledger.pub"
echo "== contracts probe (E0061)"; python3 tools/l1probe.py . 
echo "== kill after every ledger line"; python3 sweep.py
echo "== kill sweeps: clean, reject, approve, jailed, with the outside witness"; for k in clean reject approve jail; do python3 crash.py --story $k --single --stand-in-signature --witness | head -2; done
echo "== stand-in deleted, ticket worker (slots 2 and 3)"; python3 tools/no_standin.py double
echo "== double kill"; python3 double.py 4 3
[ "$1" = quick ] || { echo "== all tests, L3 in Chromium, empty HOME"; HOME="$(mktemp -d)" timeout 500 python3 -m pytest -q -p no:cacheprovider tests 2>&1 | tail -6 ; }
if [ "$1" != nobreaks ] && [ "$1" != quick ]; then echo "== planted breaks (108; over 20 minutes)"; python3 breaks_slice.py; fi
rm -rf "$T"
