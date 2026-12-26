#!/bin/sh
# NOCA agent approval pause and resume, scripted model, no VM. Deps go to a temp dir (about 120 MB, about 15 s).
set -eu
W=$(cd "$(dirname "$0")" && pwd); A=/tmp/claude-0/s/810509977660/bench/NOCA/agent
S=${DEPS:-$(mktemp -d)}
[ -d "$S/pydantic_ai" ] || pip install -q --target "$S" "pydantic>=2.12.5,<3" "pydantic-ai-slim[openai,mcp]==2.54.0" "httpx2>=2.12,<3" "httpx<1" "Pillow>=13,<14" "PyYAML>=6,<7" "cryptography>=43,<51" "jsonschema>=4.23,<5" "pytest~=9.1" 2>/dev/null
cd "$A"; echo "NOCA $(git rev-parse --short HEAD): pytest tests/test_controls.py"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$S:src" python3 -B -m pytest -p no:cacheprovider -v tests/test_controls.py 2>&1 | grep -E "approv|denial|pause|passed|failed"
