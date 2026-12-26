#!/bin/sh
# sh run.sh   (about 3 minutes; python3 with pytest, node with Playwright). Throwaway copies, empty HOME, stripped env.
W=$(cd "$(dirname "$0")" && pwd); R=$(cd "$W/../../.." && pwd); B="$R/bench/r012/w9768/master"
T=$(mktemp -d); mkdir "$T/base" "$T/new" "$T/home"; cp -r "$B/." "$T/base"; cp -r "$B/." "$T/new"
(cd "$T/new" && patch -p1 -s < "$W/change.diff" && cp "$W/tests/test_worker_requests.py" tests/) || exit 1
cp "$W/control.py" "$W/breaks_req.py" "$T/"
clean() { env -i PATH="$PATH" HOME="$T/home" PYTHONDONTWRITEBYTECODE=1 PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-}" NODE_PATH="${NODE_PATH:-}" "$@"; }
echo "== control, unchanged base";  (cd "$T/base" && clean python3 ../control.py)
echo "== same script, changed";     (cd "$T/new" && clean python3 ../control.py)
echo "== new tests";                (cd "$T/new" && clean timeout 120 python3 -m pytest -q -p no:cacheprovider tests/test_worker_requests.py 2>&1 | tail -4)
echo "== all tests";                (cd "$T/new" && clean timeout 280 python3 -m pytest -q -p no:cacheprovider tests 2>&1 | tail -6)
echo "== planted breaks, this change"; (cd "$T/new" && clean timeout 250 python3 ../breaks_req.py)
echo "== contract plants, settings"; (cd "$T/new" && clean timeout 250 python3 check.py --only settings 2>&1 | tail -6)
echo "== planted breaks, slice (E0067)"; (cd "$T/new" && clean timeout 250 python3 breaks_slice.py 2>&1 | tail -4)
rm -rf "$T"
