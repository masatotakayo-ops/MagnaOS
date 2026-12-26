#!/bin/sh
# sh run.sh   : E0079's master plus this change, first with the stand-in, then with the stand-in class
# deleted and the second worker plugged in. Root on Linux (the jail test). About 4 minutes.
H=$(cd "$(dirname "$0")" && pwd); export PYTHONDONTWRITEBYTECODE=1; T=$(mktemp -d)
story() { python3 -m aurora_slice --ledger "$T/$1" | grep -E "^(CHECK|LEDGER|MOCKED NOCA)|SAY .*approve the send|Done|done"; echo "exit $?"; }
run() {
  echo "core.py sha256 $(sha256sum aurora_slice/core.py | cut -c1-16)   worker.py $(sha256sum aurora_slice/worker.py | cut -c1-16)"
  echo "stand-in class present: $(grep -c '^class MockNoca' aurora_slice/mocks.py)"
  echo "== full story";  story "$1"
  echo "== injection and adapter tests"; python3 -m pytest -q -p no:cacheprovider tests/test_worker_plug.py 2>&1 | tail -2
  echo "== kill sweep";  python3 sweep.py
  echo "== double kill"; python3 double.py 4 3
}
cp -r "$H/master" "$T/a"; cp -r "$H/master" "$T/b"
echo "######## A: stand-in worker"; cd "$T/a" && run a
cd "$T/b" || exit 1
cp "$H/plug/worker.py" aurora_slice/worker.py
python3 -c 'p="aurora_slice/mocks.py"; t=open(p).read(); a=t.index("class MockNoca:"); b=t.index("class MockBuzz:"); open(p,"w").write(t[:a]+t[b:])'
echo "######## B: stand-in deleted, second worker"; run b
rm -rf "$T"
