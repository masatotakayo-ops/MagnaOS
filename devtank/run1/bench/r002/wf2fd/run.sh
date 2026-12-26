#!/bin/sh
# One command: sh bench/r002/wf2fd/run.sh  (about 1 minute). Reruns both experiments, licence diff, matrix, lint, gapfind.
set -eu
W=$(cd "$(dirname "$0")" && pwd); B=/tmp/claude-0/s/810509977660/bench; R=$W/../../..
mkdir -p "$W/out"
sh "$W/gate_spike.sh" > "$W/out/gate_spike.txt" 2>&1
sh "$W/noca_approval.sh" > "$W/out/noca_approval.txt" 2>&1
terms() { sed -n '/TERMS AND CONDITIONS/,/END OF TERMS/p' "$1" | tr -s ' \n' '  ' | tr ' ' '\n'; }
T=$(mktemp); terms $B/AgentVerse-OS/LICENSE > $T
{ for d in NOCA OpenShell agents buzz livekit; do echo "$d words differing from AgentVerse Apache-2.0 terms: $(terms $B/$d/LICENSE | diff $T - | grep -c '^[<>]' || true)"; done
for d in freefall hover skyfall; do echo "$d: $(head -1 $B/$d/LICENSE)"; done; head -1 $B/NOCA/LICENSE; head -1 $B/OpenShell/LICENSE
for u in coder/coder/v2.37.14 moghtech/komodo/main mickael-kerjean/filestash/master ONLYOFFICE/DocumentServer/master; do echo "$u: $(curl -s -m 15 https://raw.githubusercontent.com/$u/LICENSE | grep -v '^[[:space:]]*$' | head -2 | tr -s ' ' | tr '\n' ' ')"; done; } > "$W/out/licences.txt"; rm -f $T
{ U=https://www.keycloak.org/docs-api/latest/rest-api/index.html; echo "$U"; curl -s -m 20 $U | grep -oE '/admin/realms/\{realm\}/(groups|users)\b' | sort | uniq -c; } > "$W/out/keycloak_rest.txt"
python3 -B "$W/make_master.py"
python3 -B $R/bench/r001/wd07f/matrixlint.py $R/bench/spec/features.json "$W/MASTER.md" > "$W/out/lint.txt" || true
python3 -B /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix $R/bench/spec/features.json "$W/MASTER.md" > "$W/out/gapfind.txt" || true
tail -1 "$W/out/lint.txt"; tail -1 "$W/out/gapfind.txt"
