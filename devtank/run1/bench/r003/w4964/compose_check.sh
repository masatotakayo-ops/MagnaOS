#!/bin/sh
# Renders Buzz's stock compose file with and without AURORA's one-line override. No daemon needed.
W=$(cd "$(dirname "$0")" && pwd); F=/tmp/claude-0/s/810509977660/bench/buzz/deploy/compose/compose.yml
D=$(mktemp -d); : > $D/.env
for v in $(grep -oP '\$\{\K[A-Z_0-9]+(?=:\?)' $F | sort -u); do export $v=x; done
echo "stock:    $(docker compose --project-directory $D -f $F config --images | grep -E 'redis|silo' | tr '\n' ' ')"
echo "override: $(docker compose --project-directory $D -f $F -f $W/buzz-redis.override.yml config --images | grep -E 'redis|silo' | tr '\n' ' ')"
rm -rf $D
