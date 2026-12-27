#!/bin/sh
# sh live.sh build : a copy of tree/, empty stack, wizard, then the work and team checks (they make jobs and a group); the stack stays up.
# sh live.sh check : the Arabic windows walk, the older Arabic check, the three-places checks, then down -v. (sh live.sh down to stop early.)
W=$(cd "$(dirname "$0")" && pwd); P=r28c4; mkdir -p "$W/out" "$W/live_shots"
if [ "$1" = build ]; then T=$(mktemp -d); cp -r "$W/tree" "$T/m"; rm -f "$T/m/deploy/.env"; echo "$T/m" > "$W/out/stack_dir"; fi
M=$(cat "$W/out/stack_dir"); G="$M/deploy/g5_all.sh"; export SHOTS="$W/live_shots"
case $1 in
  build) sh "$G" $P wizard; echo "exit wizard $?"; timeout 330 sh "$G" $P work; echo "exit work $?";;
  check) trap 'sh "$G" $P down' EXIT
    [ -f "$M/deploy/.env" ] || exit 2
    timeout 450 sh "$G" $P arabic; echo "exit arabic $?";;
  places) trap 'sh "$G" $P down' EXIT; timeout 560 sh "$G" $P places; echo "exit places $?";;
  down) sh "$G" $P down;;
esac
