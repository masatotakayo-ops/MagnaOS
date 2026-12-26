#!/bin/sh
# Rebuild ./master from E0053 and the entries merged into it. Each step runs the suite before the next.
cd "$(dirname "$0")"
rm -rf master; cp -r ../../r009/w91da/master master; find master -name __pycache__ | xargs rm -rf
t() { (cd master && python3 -B -m pytest -q -p no:cacheprovider tests 2>&1 | tail -1); }
echo "== E0053"; t
echo "== E0049"; sh merge.sh ../../r009/w187c/master; cp -r ../../r009/w187c/master/specs/. master/specs/; t
echo "== E0054"; sh merge.sh ../../r009/w35ac/master; python3 -B union.py master/tests/test_adapters.py; python3 -B fix_places.py; t
echo "== slot 2 (joiner, approver)"; python3 -B fix_slot2.py; t
echo "== E0051"; sh merge.sh ../../r009/w0bd5/master; for f in master/tests/test_adapters.py master/tests/test_drift.py; do python3 -B union.py $f; done; t
echo "== paused and interrupted workers"; python3 -B fix_pause.py; t
echo "== specs"; (cd master && python3 -B tools/gen.py specs >/dev/null && python3 -B tools/analyze.py > spec/analyze.txt && tail -1 spec/analyze.txt)
echo "== E0044 and E0048"; python3 -B fix_front.py; t
