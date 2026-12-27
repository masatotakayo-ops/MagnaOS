# sh run.sh <master folder> <wide|narrow> a|b|s   (no Docker; each part finishes under 300 s)
cd "$(dirname "$0")"; export VIEW=$2 OUT=out_$(basename $1)
case $3 in
 a) MS=60000 timeout 298 python3 -B serve.py $1 node check.js wall stage evolve aurora teach;;
 b) MS=90000 timeout 200 python3 -B serve.py $1 node check.js flows; timeout 90 python3 -B serve.py $1 node chips.js;;
 s) timeout 298 python3 -B serve.py $1 node check.js soak;;
esac
