#!/bin/sh
# sh seeded.sh : the usual seeded staging realm with this change: E0120's browser checks, setup closed. down -v.
W=$(cd "$(dirname "$0")" && pwd); P=r24c003; T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
trap '$C down -v >/dev/null 2>&1; rm -rf "$T"; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers"' EXIT
export NODE_PATH=${NODE_PATH:-/usr/local/lib/node_modules_global}
timeout 330 sh deploy/up.sh $P > "$T/up.log" 2>&1 || { tail -20 "$T/up.log"; exit 1; }
IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice))
timeout 150 node "$W/../../r023/w3651/browser.js" $IP "$(sed -n 's/^STAGING_PASSWORD=//p' deploy/.env)"; R=$?
$C exec -T slice python -c 'import urllib.request as u
try: u.urlopen("http://127.0.0.1:8765/setup")
except Exception as e: print("seeded realm, GET /setup:", e.code, e.read().decode())'
exit $R
