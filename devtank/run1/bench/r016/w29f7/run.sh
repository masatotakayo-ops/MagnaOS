#!/bin/sh
# One command: sh run.sh  (from this folder). Rebuilds the designs on a fresh copy of the G3 master, then checks them.
cd "$(dirname "$0")" || exit 1
rm -rf master && cp -r ../../r015/we262/master master && find master -name __pycache__ -prune -exec rm -rf {} +
cp gen_designs.py master/tools/designs.py && cp ../../spec/architecture.md master/spec/ && cp test_designs.py master/tests/ || exit 1
echo 'subprocess.run([sys.executable, "-B", str(ROOT / "tools/designs.py"), str(ROOT), str(out)], check=True)' | sed 's/^/    import subprocess; /' >> master/tools/gen.py
python3 -B master/tools/gen.py || exit 1
(cd master && timeout 200 python3 -B -m pytest -q -p no:cacheprovider tests/test_designs.py tests/test_specs.py tests/test_adapters.py tests/test_drift.py) 2>&1 | tail -8
echo "--- same test on the unchanged master"
rm -rf base && cp -r ../../r015/we262/master base && cp test_designs.py base/tests/
(cd base && timeout 100 python3 -B -m pytest -q -p no:cacheprovider tests/test_designs.py) 2>&1 | tail -3
rm -rf base
echo "--- planted breaks"
python3 -B plants.py
