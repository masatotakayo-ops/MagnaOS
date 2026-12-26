# sh control.sh : the previous master (E0079) under this round's kill sweeps (its grammar has no "reject", so "deny" is typed;
# its stand-in takes jailed code from .code, as ours does)
cd "$(dirname "$0")" || exit 1; export PYTHONDONTWRITEBYTECODE=1
T=$(mktemp -d); cp -r ../../r014/w7404/master "$T/m"; sed 's/"reject ") + i/"deny ") + i/; s/self\.acts = WORKER/self.code = WORKER/; s/, workers$//; s/after(workers.Port, "__call__")/after(mocks.MockNoca, "__call__")/' master/crash.py > "$T/m/crash.py"
cd "$T/m"; for k in clean reject approve jail; do echo "== E0079 $k"; timeout 250 python3 crash.py --story $k --single --stand-in-signature 2>&1 | head -5; done
