# sh live.sh <project> : staging stack up from a copy of tree, signed-in browser check, down -v. One command.
H=$(cd "$(dirname "$0")" && pwd); P=$1; T=$(mktemp -d); cp -r $H/tree $T/m; D=$T/m/deploy
C="docker compose -p $P -f $D/compose.yaml --env-file $D/.env"
down() { $C down -v --remove-orphans >/dev/null 2>&1; echo "containers left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l), volumes left: $(docker volume ls -q --filter label=com.docker.compose.project=$P | wc -l)"; rm -rf $T; }
trap down EXIT
S=$(date +%s)
timeout ${UPT:-420} sh $D/up.sh $P > $H/live_up.log 2>&1 || { echo "STACK NOT UP (not run)"; tail -8 $H/live_up.log; exit 1; }
echo "stack up in $(($(date +%s)-S)) s"
export PW=$(sed -n 's/^STAGING_PASSWORD=//p' $D/.env) NODE_PATH=$(npm root -g) OUT=$H/out_live
IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice))
for v in ${VIEWS:-wide narrow}; do VIEW=$v MS=${MS:-20000} timeout 130 python3 -B $D/forward.py $IP node $H/check.js ${SURFS:-wall evolve aurora}; done
