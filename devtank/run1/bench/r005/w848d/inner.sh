# inside the namespaces: no external network, state on a tmpfs that vanishes on exit
set -eu
HERE=$1; X=$2; SRC=$3
python3 -I -c 'import socket,fcntl,struct;s=socket.socket();fcntl.ioctl(s,0x8914,struct.pack("16sh",b"lo",0x49))'
mount -t tmpfs -o mode=755 t /mnt
mkdir /mnt/state /mnt/repo /mnt/run /mnt/apps /mnt/home /mnt/out
cp "$X/cloudd" /mnt/cloudd; cp -r "$X/store" /mnt/repo/store
cp "$HERE/probe.py" "$HERE/fakedocker.py" /mnt/
python3 -I "$HERE/routes.py" "$SRC" > /mnt/routes.tsv
chown -R nobody:nogroup /mnt
cd /mnt
AS="setpriv --reuid=65534 --regid=65534 --clear-groups env -i PATH=/usr/bin:/bin:/usr/local/bin HOME=/mnt/home"
$AS python3 -I /mnt/fakedocker.py /mnt/docker.sock 2> /mnt/out/fakedocker.log &
sleep 1
$AS CLOUDD_DOCKER_SOCKET=/mnt/docker.sock CLOUDD_EDGE_HOST=bench.invalid CLOUDD_STATE_DIR=/mnt/state CLOUDD_REPO_DIR=/mnt/repo CLOUDD_ENV_FILE=/mnt/state/cloudd.env \
  CLOUDD_EDGE_RUN_DIR=/mnt/run CLOUDD_APPS_DATA_DIR=/mnt/apps CLOUDD_LISTEN=127.0.0.1:7100 CLOUDD_EDGE_BRIDGE_LISTEN=127.0.0.1:7101 \
  ./cloudd serve > /mnt/out/cloudd.log 2>&1 &
PID=$!
$AS python3 -I /mnt/probe.py /mnt/routes.tsv /mnt/out || { cat /mnt/out/cloudd.log; exit 1; }
./cloudd --version > /mnt/out/version.txt
kill $PID
mkdir -p "$HERE/out"; cp /mnt/out/* "$HERE/out/"; cp /mnt/routes.tsv "$HERE/out/"; cp "$X/manifest.json" "$HERE/out/manifest.json"
python3 -I "$HERE/rows.py" "$HERE/base_E0022.md" "$HERE/out/census.tsv" > "$HERE/out/rows.tsv"
cat "$HERE/out/summary.txt" "$HERE/out/rows.tsv"
