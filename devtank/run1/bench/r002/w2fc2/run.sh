#!/bin/sh
# under 10 s; needs the bench clones
cd "$(dirname "$0")"
B=/tmp/claude-0/s/810509977660/bench
export PYTHONDONTWRITEBYTECODE=1
echo "## tests"; PYTHONPATH=. python3 test_gate.py
echo "## gate"; python3 licence_gate.py bom.json; echo "exit=$?"
echo "## NOCA and OpenShell LICENSE vs buzz Apache text (only the appendix copyright line may differ)"
for d in NOCA OpenShell; do echo "== $d"; head -1 $B/$d/LICENSE
 tail -n +2 $B/$d/LICENSE | sed 's/^[ \t]*//;/^$/d' >a.tmp; sed 's/^[ \t]*//;/^$/d' $B/buzz/LICENSE >b.tmp; diff a.tmp b.tmp; done; rm -f a.tmp b.tmp
echo "## store"; cd $B/AgentVerse-OS
echo "manifests=$(ls store/*/manifest.yaml | wc -l) with_licence_key=$(grep -lE '^\s*licen[cs]e:' store/*/manifest.yaml | wc -l) distinct_images=$(grep -rhE '^\s*image:' store/*/compose.yaml | awk '{print $2}' | sort -u | wc -l)"
echo "## floating core tag"; grep -n 'KOMODO_IMAGE_TAG=' bootstrap/komodo/compose.env.template
echo "## hard dependency"; grep -n 'livekit-local-inference' $B/agents/livekit-agents/pyproject.toml
