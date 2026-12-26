#!/bin/sh
# Rerun: sh prove.sh . Clones the master into an empty folder with an empty HOME and runs the one command,
# then plants one hazard per fresh clone and compares plain pytest with check.py.
W=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir "$T/src" "$T/home"; cp -r "$W/master/." "$T/src"; find "$T/src" -name __pycache__ -exec rm -rf {} +
git -C "$T/src" init -q && git -C "$T/src" add -A && git -C "$T/src" -c user.name=c -c user.email=c@c commit -qm m
clean() { env -i PATH="$PATH" HOME="$T/home" "$@"; }
# pytest may be installed per user: keep it importable under the empty HOME
UB=$(python3 -m site --user-base)
git clone -q "$T/src" "$T/clean"
echo "== empty checkout, empty environment: python3 check.py"
(cd "$T/clean" && clean PYTHONUSERBASE="$UB" python3 check.py); echo "exit $?"
echo "== ignored by the product repo's .gitignore (empty = none)"
(cd "$T/src" && git ls-files | while read f; do git -C /home/user/MagnaOS check-ignore --no-index "aurora/$f"; done)

echo "== hazards: exit code of plain 'python3 -m pytest -q' and of 'python3 check.py' (0 = says pass)"
run() { # name, setup, extra env
  rm -rf "$T/h"; mkdir "$T/h"; git clone -q "$T/src" "$T/h/c"
  (cd "$T/h/c" && eval "$2"
   clean PYTHONUSERBASE="$UB" $3 python3 -B -m pytest -q -p no:cacheprovider >"$T/plain" 2>&1; a=$?
   clean PYTHONUSERBASE="$UB" $3 python3 check.py >"$T/guard" 2>&1; b=$?
   printf '%-36s plain=%s check=%s | plain: %s | check: %s\n' "$1" $a $b "$(tail -1 "$T/plain")" "$(grep '^tests passed' "$T/guard" | cut -d';' -f1)")
}
run "none (control)" ":" ""
run "test file deleted" "rm tests/test_buzz.py" ""
run "new contract, no test" "echo 'X = 1' > aurora_contracts/adapters/store.py" ""
run "contract and its test deleted" "rm tests/test_buzz.py aurora_contracts/adapters/buzz.py; sed -i '/adapters\/buzz/d' breaks.py" ""
run "test skipped" "sed -i 's/^def test_group_and/@pytest.mark.skip\ndef test_group_and/' tests/test_buzz.py" ""
run "test gutted to assert True" "printf 'def test_x():\n    assert True\n' > tests/test_permissions.py" ""
run "PYTEST_ADDOPTS keeps one test" ":" "PYTEST_ADDOPTS=-kblocked_package"
run "contract broken (control)" "sed -i 's/DM_CAP = 9/DM_CAP = 10/' aurora_contracts/adapters/buzz.py" ""

echo "== no pytest installed"
python3 -m venv "$T/bare" && (cd "$T/clean" && clean "$T/bare/bin/python" check.py); echo "exit $?"
