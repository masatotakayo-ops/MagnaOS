# sh local.sh <tree> <port>: no Docker, harness + walk
W=$(cd "$(dirname "$0")" && pwd); d=$(mktemp -d)
python3 -B $W/harness_base.py $1 $2 $d >$d/srv.log 2>&1 & S=$!
sleep 2; NODE_PATH=$(npm root -g) timeout 200 node $W/walk.js http://127.0.0.1:$2; R=$?; kill $S; exit $R
