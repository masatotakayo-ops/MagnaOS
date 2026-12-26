#!/bin/sh
# One command from an empty copy: sh run.sh        (about 15 minutes with breaks; python3 with pytest, node with Playwright)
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
echo "== double kill"; python3 double.py 4 3
echo "== all tests, L3 in Chromium, empty HOME"; HOME="$(mktemp -d)" timeout 280 python3 -m pytest -q -p no:cacheprovider tests 2>&1 | tail -6
if [ "$1" != nobreaks ]; then echo "== planted breaks"; python3 breaks_slice.py; fi
rm -rf "$T"
