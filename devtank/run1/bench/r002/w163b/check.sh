#!/bin/sh
# Re-runs the pause probe (about 70 s) and prints the figures the statement claims.
cd "$(dirname "$0")"
PY=${PY:-/tmp/claude-0/s/810509977660/scratchpad/noca-venv/bin/python}
if [ ! -x "$PY" ]; then
  uv venv --python 3.13 "${TMPDIR:-/tmp}/noca-check-venv" && VIRTUAL_ENV="${TMPDIR:-/tmp}/noca-check-venv" uv pip install 'pydantic-ai-slim[openai,mcp]==2.54.0' 'httpx2>=2.12,<3' 'Pillow>=13,<14' PyYAML 'cryptography>=43,<51' jsonschema
  PY="${TMPDIR:-/tmp}/noca-check-venv"/bin/python
fi
"$PY" noca_probe.py > noca_probe.check.json && "$PY" -c "
import json
d=json.load(open('noca_probe.check.json'))
for s in d['scenarios']: print(s['task'], s['command'], {k:(s[k]['status'] if 'status' in s[k] else 'recorded', s[k]['effects']) for k in ('after_run','after_respond','after_resume') if k in s})
print(d['needs_approval'])
"
