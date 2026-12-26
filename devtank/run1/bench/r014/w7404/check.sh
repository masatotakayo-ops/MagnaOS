# sh check.sh : all tests on an empty HOME (L3 in Chromium included)
cd "$(dirname "$0")/master" && HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 timeout 280 python3 -m pytest -q -p no:cacheprovider tests 2>&1 | tail -${1:-6}
