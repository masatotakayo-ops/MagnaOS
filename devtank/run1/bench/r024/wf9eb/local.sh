#!/bin/sh
W=$(cd "$(dirname "$0")" && pwd); python3 -B "$W/local_wizard.py" > "$W/out/local_post.txt" 2>&1 & SP=$!
sleep 1; CODE=right PW=abcdefghijklmnop SHOTS="$W/out" NODE_PATH=${NODE_PATH:-/usr/local/lib/node_modules_global} timeout 130 node "$W/browser_setup_only.js" 127.0.0.1 setup; kill $SP
