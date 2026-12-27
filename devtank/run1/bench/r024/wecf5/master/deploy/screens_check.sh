#!/bin/sh
# sh deploy/screens_check.sh <project> [picture folder]: against a freshly started stack (sh deploy/up.sh <project>).
# Linux only (reaches the slice by its container address). Needs Node with Playwright on the host.
D=$(cd "$(dirname "$0")" && pwd)
C=$(docker ps -q --filter "label=com.docker.compose.project=$1" --filter "label=com.docker.compose.service=slice")
IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$C")
PW=$(sed -n "s/^STAGING_PASSWORD=//p" "${ENVFILE:-$D/.env}")
NODE_PATH=${NODE_PATH:-/opt/node22/lib/node_modules} timeout 280 node "$D/screens_check.js" "$IP" "$PW" $2
