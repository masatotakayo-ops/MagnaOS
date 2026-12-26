#!/bin/sh
# sh link.sh MASTER_FOLDER [CLONES]  puts one link per cloned project beside MASTER.md, so the
# plain gapfind command (no --roots) and plaincheck.py resolve clone paths. Re-run after a reboot.
set -e
D=${1:?master folder}; B=${2:-/tmp/claude-0/s/810509977660/bench}
for c in AgentVerse-OS NOCA OpenShell agents buzz freefall hover livekit skyfall tauri; do
  [ -d "$B/$c" ] || { echo "no clone $B/$c" >&2; exit 1; }
  ln -sfn "$B/$c" "$D/$c"
done
echo "linked 10 clones into $D"
