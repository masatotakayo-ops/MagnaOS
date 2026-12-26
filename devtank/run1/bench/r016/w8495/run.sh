#!/bin/sh
# Referee: sh run.sh   (about 3 minutes here). Fixture up, smoke twice, planted faults, down -v.
cd "$(dirname "$0")" || exit 1
P=r16c004; F=deploy/smoke-fixture.yaml; export COMPOSE=$PWD/$F
dc() { docker compose -p $P -f $F "$@"; }
# the two local images need no network in the build (COPY only)
dc up -d --build --wait --wait-timeout 240 >up.log 2>&1 || { tail -20 up.log; dc down -v >/dev/null 2>&1; exit 1; }
smoke() { sh deploy/smoke.sh $P; echo "exit $?"; }
echo "===== clean run 1 (sh)"; smoke
echo "===== clean run 2, same stack (bash --posix)"; bash --posix deploy/smoke.sh $P; echo "exit $?"
sh faults.sh $P $F
dc down -v >/dev/null 2>&1; echo "left running: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l)"
