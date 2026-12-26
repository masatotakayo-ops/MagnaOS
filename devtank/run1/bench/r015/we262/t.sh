# sh t.sh [log] : all master tests on an empty HOME
cd "$(dirname "$0")/master" && HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 timeout 560 python3 -m pytest -q -p no:cacheprovider tests > "../${1:-t.out}" 2>&1; grep -E "^FAILED|^ERROR|passed|failed" "../${1:-t.out}" | tail -30
