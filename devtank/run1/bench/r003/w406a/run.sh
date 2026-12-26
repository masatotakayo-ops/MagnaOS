#!/bin/sh
# usage: sh run.sh   (a few seconds)
set -u
cd "$(dirname "$0")"
B=${BENCH:-/tmp/claude-0/s/810509977660/bench}
{ echo "AgentVerse $(git -C $B/AgentVerse-OS rev-parse --short HEAD), buzz $(git -C $B/buzz rev-parse --short HEAD)"
ok=0; bad=0; TAB=$(printf '\t')
while IFS="$TAB" read -r id f n want; do
  got=$(sed -n "${n}p" "$B/$f")
  if printf '%s' "$got" | grep -qF -- "$want"; then r=OK; ok=$((ok+1)); else r=FAIL; bad=$((bad+1)); fi
  echo "$r $id sed -n ${n}p $f"; echo "    $got"
done < anchors.tsv
echo "anchors ok=$ok fail=$bad"
echo "login-server or headscale mentions in AgentVerse cloudd, agents, bootstrap: $(grep -rniE 'login.server|headscale' $B/AgentVerse-OS/cloudd/src $B/AgentVerse-OS/agents/src $B/AgentVerse-OS/bootstrap | wc -l)"
} > anchors.out
python3 -I widget_probe.py $B/AgentVerse-OS/desktop/src/lib/widgets.svelte.ts > widget_probe.out 2>&1
python3 -I services.py > services.out
tail -2 anchors.out; cat widget_probe.out services.out
cd ../../..
python3 -B bench/r001/wd07f/matrixlint.py bench/spec/features.json bench/r003/w406a/matrix.md > bench/r003/w406a/lint.txt; tail -1 bench/r003/w406a/lint.txt
python3 -B /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix bench/spec/features.json bench/r003/w406a/matrix.md > bench/r003/w406a/gapfind.txt; tail -1 bench/r003/w406a/gapfind.txt
