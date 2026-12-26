#!/bin/sh
# about 60 s with a warm uv cache; needs the bench clones, uv, redis-server, docker compose
cd "$(dirname "$0")"; W=$(pwd); C=/tmp/claude-0/s/810509977660/bench/agents
export PYTHONDONTWRITEBYTECODE=1
V=${VENV:-/tmp/claude-0/s/810509977660/scratchpad/w4964-venv}
if [ ! -x $V/bin/python ]; then uv venv -q $V --python 3.13
  uv pip install -q --python $V/bin/python -r deps.txt
  uv pip install -q --python $V/bin/python --no-deps livekit-plugins-silero==1.9.7; fi
echo "## installed local-inference packages: $(uv pip list --python $V/bin/python 2>/dev/null | grep -c local-inference)"
echo "## upstream dependency line"; grep -n livekit-local-inference $C/livekit-agents/pyproject.toml
echo "## resolve livekit-agents==1.9.7 with the override"
echo "livekit-agents==1.9.7" | uv pip compile -q - --override overrides.txt --python-version 3.13 --no-header > resolve.txt
echo "packages=$(grep -c == resolve.txt) local-inference=$(grep -c ^livekit-local-inference resolve.txt)"
echo "## without the package, no stub"; PYTHONPATH=$C/livekit-agents:$C/tests timeout 100 $V/bin/python probe.py nostub
echo "## without the package, AURORA stub"
PYTHONPATH=$W/stub:$C/livekit-agents:$C/tests timeout 200 $V/bin/python probe.py stub $C/tests/test_realtime/hello_world.wav $C/tests/test_realtime/weather_question.wav 2>/dev/null
echo "## LiveKit server (meetings) mentions of local-inference: $(grep -rl local.inference /tmp/claude-0/s/810509977660/bench/livekit | wc -l) files"
echo "## buzz redis and silo images"; sh compose_check.sh
echo "## BSD Redis compatibility"; python3 redis_compat.py
echo "## licence gate"; python3 gate_full.py
