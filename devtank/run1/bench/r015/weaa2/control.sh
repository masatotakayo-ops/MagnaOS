#!/bin/sh
# The same deletion and plug on the unchanged master (base/), then the browser tests with the second worker.
H=$(cd "$(dirname "$0")" && pwd); export PYTHONDONTWRITEBYTECODE=1; T=$(mktemp -d)
cp -r "$H/base" "$T/c"; cp -r "$H/base" "$T/n"; cp "$H/master/tests/test_worker_plug.py" "$T/n/tests/"
echo "== unchanged master: new tests"; (cd "$T/n" && python3 -m pytest -q -p no:cacheprovider tests/test_worker_plug.py --tb=no 2>&1 | grep -E "FAILED|passed|failed")
cd "$T/c" || exit 1
python3 -c 'p="aurora_slice/mocks.py"; t=open(p).read(); a=t.index("class MockNoca:"); b=t.index("class MockBuzz:"); open(p,"w").write(t[:a]+t[b:])'
echo "== unchanged master, stand-in deleted: full story"; python3 -m aurora_slice --ledger "$T/s" 2>&1 | tail -1
cp -r "$H/master" "$T/m"; cp "$H/plug/worker.py" "$T/m/aurora_slice/worker.py"; cd "$T/m" || exit 1
python3 -c 'p="aurora_slice/mocks.py"; t=open(p).read(); a=t.index("class MockNoca:"); b=t.index("class MockBuzz:"); open(p,"w").write(t[:a]+t[b:])'
echo "== changed, stand-in deleted: browser and server tests"; HOME=$(mktemp -d) timeout 250 python3 -m pytest -q -p no:cacheprovider tests/test_l3.py tests/test_slice.py 2>&1 | tail -8
rm -rf "$T"
