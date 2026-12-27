#!/bin/sh
# sh windows.sh : the Arabic windows walk on the stack live.sh build left up (signs in as lena through the served page)
W=$(cd "$(dirname "$0")" && pwd); M=$(cat "$W/out/stack_dir"); P=${P:-r28c4}; C="docker compose -p $P -f $M/deploy/compose.yaml --env-file $M/deploy/.env"
IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $($C ps -q slice))
mkdir -p "$W/live_shots"; NODE_PATH=$(npm root -g) WHO=${WHO:-lena} PW="pw-$(sed -n 's/^STAGING_PASSWORD=//p' $M/deploy/.env | cut -c1-20)" timeout 560 python3 -B "$M/deploy/forward.py" $IP node "$M/deploy/arabic_windows.js" "$W/live_shots"
