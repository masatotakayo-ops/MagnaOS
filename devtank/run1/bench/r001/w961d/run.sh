#!/bin/sh
# One command: sh bench/r001/w961d/run.sh   (about 40 s)
set -u
W=$(cd "$(dirname "$0")" && pwd); B=/tmp/claude-0/s/810509977660/bench
export PYTHONDONTWRITEBYTECODE=1
mkdir -p $W/ev
[ -d $W/deps/websockets ] || pip install -q --no-compile --target $W/deps --no-deps websockets==15.0.1 mcp==1.30.0 httpx httpcore httpx-sse pydantic-settings python-dotenv typing-inspection
T="tests/test_gate_always_ask.py tests/test_gate_floor.py tests/test_local_decider.py tests/test_routines.py tests/test_routine_capture.py tests/test_egress_allowlist.py tests/test_voice_local.py tests/test_mcp_tool_errors.py tests/test_protocol_spec.py"
(cd $B/freefall && echo "freefall $(git rev-parse --short HEAD): pytest $T" && PYTHONPATH=$W/deps:src timeout 250 python3 -B -m pytest -p no:cacheprovider -q --junitxml=$W/ev/pytest.xml $T 2>&1 | tail -20) > $W/ev/pytest.txt
python3 -c "import xml.etree.ElementTree as E;s=E.parse('$W/ev/pytest.xml').getroot().find('testsuite').attrib;print('SUMMARY',{k:s[k] for k in ('tests','failures','errors','skipped','time')})" >> $W/ev/pytest.txt
(cd $B/freefall && PYTHONPATH=$W/deps:src python3 -B $W/gate_demo.py) > $W/ev/gate_demo.txt 2>&1
echo "store manifests: $(ls $B/AgentVerse-OS/store/*/manifest.yaml | wc -l)" > $W/ev/store_count.txt
curl -s -m 20 https://www.keycloak.org/docs/latest/server_admin/index.html | sed 's/<[^>]*>/ /g' | grep -iE "Passkey Authentication|Synchronizing LDAP|SCIM" | head -12 > $W/ev/keycloak_docs.txt
{ A=$B/AgentVerse-OS; echo "commit $(git -C $A rev-parse --short HEAD)"; head -3 $A/LICENSE; grep -n '^license' $A/*/Cargo.toml
echo "core language: Rust"; wc -l $A/cloudd/src/*.rs | tail -1
grep -rnE 'cargo (build|zigbuild)|npm run build' $A/scripts/release.sh $A/README.md | head -8
echo "routes in cloudd/src/api.rs: $(grep -c '\.route(' $A/cloudd/src/api.rs)"; grep -n 'openapi.json\|API has no\|^//! authorization\|API has no authorization' $A/cloudd/src/api.rs | head; } > $W/ev/agentverse_base.txt
python3 -B $W/build.py | tee $W/ev/build.txt
python3 -B /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix $W/../../spec/features.json $W/matrix.md > $W/ev/gapfind.txt
tail -1 $W/ev/gapfind.txt
