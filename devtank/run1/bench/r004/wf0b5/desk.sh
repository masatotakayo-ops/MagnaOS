#!/bin/sh
# sh desk.sh  (under 30 s). Writes out/desk.txt.
cd "$(dirname "$0")"; B=/tmp/claude-0/s/810509977660/bench; mkdir -p out; export PYTHONDONTWRITEBYTECODE=1
{
IP=$(hostname -I | awk '{print $1}')
echo "== 1 Freefall: relay plus verbatim client address rule (run here)"
PYTHONPATH=$PWD/master/ev/deps:$B/freefall/src timeout 120 python3 -B relay.py "$IP"
echo "== 1b planted defect (loopback refusal removed): the server URL must now be ACCEPT"
python3 -B loopback.py --plant "ws://$IP:8765/v1/session"
echo "== 2 Freefall says so itself (source)"
grep -n 'A remote brain over' -B1 -A1 $B/freefall/clients/core/src/transport.rs
grep -n 'remote brain' $B/freefall/protocol/README.md $B/freefall/clients/Cargo.toml $B/freefall/README.md
echo "== 3 Skyfall interface: MCP over stdio (source, not run here: macOS app)"
S=$B/skyfall/swift/Sources
grep -n '"--mcp"' $S/SkyfallApp/main.swift
grep -n 'enum Tool' $S/SkyfallSession/AgentLink.swift
grep -n 'case "tools/list"\|case "tools/call"' $S/SkyfallSession/AgentRelay.swift
grep -n 'private socket\|a spoken yes does not\|You click Allow\|wait for your click' $B/skyfall/README.md
echo "== 4 Wall: fields the dashboard returns (source)"
grep -rh -A9 '^type VMView struct' $B/NOCA/internal/vmdashboard
echo "mockup wall counts worker states:"; grep -o "held for review\|>working<\|>blocked<\|>waiting<" ../../spec/mockup.html | sort | uniq -c
grep -n 'controllers act through' $B/NOCA/README.md | cut -c1-200
} > out/desk.txt 2>&1
cat out/desk.txt
