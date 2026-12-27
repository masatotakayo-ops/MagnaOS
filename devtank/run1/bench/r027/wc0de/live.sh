# sh live.sh <project> <stage>...: copy of master, empty stack, wizard, the given g5_all stages, down -v. One command.
W=$(cd "$(dirname "$0")" && pwd); P=$1; shift; T=$(mktemp -d); cp -r $W/master $T/m; export SHOTS=$W/shots-$P
cd $T/m; trap 'sh deploy/g5_all.sh $P down; rm -rf $T' EXIT
R=0; for s in wizard "$@"; do sh deploy/g5_all.sh $P $s || R=1; [ -f deploy/.env ] || break; done; exit $R
