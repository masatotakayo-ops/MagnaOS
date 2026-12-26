#!/bin/sh
# sh jail.sh : the master's own worker jail (aurora_slice.hands.run) inside containers. --network none, --rm.
# r16c001/jail:1 is python:3.12-alpine plus util-linux, setpriv, and /usr/bin/python3 (img/Dockerfile).
M=/home/user/MagnaOS/devtank/run1/bench/r015/we262/master
W=$(cd "$(dirname "$0")" && pwd)
run() { n=$1; img=$2; shift 2; printf '%-32s ' "$n"; docker run --rm --network none -e PYTHONDONTWRITEBYTECODE=1 -v $M:/m:ro -v $W/jailprobe.py:/p.py:ro "$@" $img python3 /p.py 2>&1 | tail -1; }
I=r16c001/jail:1
docker image inspect $I >/dev/null 2>&1 || /home/user/MagnaOS/devtank/tools/docker-build-proxy.sh $W/img $I >/dev/null 2>&1
run stock-alpine-default python:3.12-alpine
run stock-alpine-privileged python:3.12-alpine --privileged
run util-linux-default $I
run util-linux-SYS_ADMIN $I --cap-add SYS_ADMIN
run util-linux-SYS_ADMIN-apparmor $I --cap-add SYS_ADMIN --security-opt apparmor=unconfined
run util-linux-SYS_ADMIN-both $I --cap-add SYS_ADMIN --security-opt apparmor=unconfined --security-opt seccomp=unconfined
run util-linux-privileged $I --privileged
