cd "$(dirname "$0")"; W=$PWD; D=/home/user/MagnaOS/devtank/run1/bench/r003/w3751/ev/deps
T=$(mktemp -d); HOME=$T PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$D:/tmp/claude-0/s/810509977660/bench/freefall/src:$W timeout 120 python3 -B probe.py 2>probe.err; rc=$?; rm -rf $T; echo exit=$rc
