# Red for the restart anchor: run restart_check.sh's comparison loop on real BEFORE and AFTER lines, then
# on a copy where the AFTER Ledger is older (fewer entries), as after restoring an old ledger volume.
cd "$(dirname "$0")" || exit 1
loop=$(sed -n '/^for d in plant finance; do/,/^done/p' master/deploy/restart_check.sh)
before=$(grep '^BEFORE ' stack.out); out=$(grep '^AFTER ' stack.out)
echo "real lines:"; (eval "$loop")
out=$(printf '%s\n' "$out" | sed 's/ledger_entries=[0-9]*/ledger_entries=100/')
echo "older Ledger planted:"; (eval "$loop"); echo "exit $?"
