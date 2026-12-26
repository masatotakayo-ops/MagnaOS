# Gate G1 INVENTORY - PASSED

Sealed checks passed: 6 of 7. Round 5. 2026-12-26 00:55

# Examiner report, gate G1 INVENTORY

Artifact judged: E0030, `bench/r005/w3887/MASTER.md` (55 rows, stated 10 covered, 30 partial, 15 missing). Clones: /tmp/claude-0/s/810509977660/bench. Scripts re-run on a copy in /tmp/g1exam, one at a time.

## Sealed checks

- S1: FAIL. The licences of LiveKit agents (Apache-2.0, agents/LICENSE:1 and agents/livekit-agents/pyproject.toml:10) and Tauri (Apache-2.0 OR MIT, tauri/LICENSE-APACHE-2.0:2, tauri/LICENSE-MIT:1, tauri/Cargo.toml:44) are right, and I confirmed 7 of the NOCA rows in 4.1 and 3 in 4.5 against their files. But the GPL and LGPL list is incomplete even against NOCA's own list. These are missing: gcc-c++ (GPL-3.0, dnf line NOCA/internal/vm/desktop.go:144, NOCA/THIRD_PARTY_DEPENDENCIES.csv:131), websockify on the dnf path (LGPL-3.0, desktop.go:144, csv:157), and BusyBox (GPL-2.0-only, pulled as an image at NOCA/internal/managedgateway/gateway.go:1863, csv:171). tigervnc and xfce4 are also absent; NOCA installs them at desktop.go:130 and 144 and labels them "distribution-specific", although both are GPL-2.0. The check requires every part, so the omissions fail it.
- S2: PASS. livekit/pkg/service/roomservice.go:82 (CreateRoom) and :194 (ListParticipants), plus livekit/pkg/telemetry/events.go:123 (participant_joined webhook), are real. The cited agents/livekit-agents/livekit/agents/voice/agent_session.py defines AgentSession, whose start() takes an rtc.Room "for input and output" (lines 934 to 986) and connects to the room (line 1072). The cited line 405 is only the class header, and the actual join, room.connect in job.py:838, is not cited.
- S3: PASS. All 9 Skyfall tool names (look, click, type, press, scroll, drag, open, screenshot, stop) sit at the cited AgentRelay.swift lines 160 to 248, and all 9 Freefall MCP tools sit at freefall/src/freefall/mcp/__init__.py:146 to 218. Freefall's message format is cited correctly: the envelope {type, id, session, ts, data} on ws /v1/session is at freefall/protocol/README.md:4, the Envelope schema at freefall-protocol.v1.json:68, and the event names at freefall/clients/protocol/src/lib.rs:15.
- S4: PASS. Both rows and table 1.2 name what is held and what AURORA writes. Settings: 8 held (Keycloak 5, AgentVerse 3), 13 partly, and 71 AURORA, recounted from ev/split.tsv as H=8, P=13, A=71. AgentVerse routes api.rs:289 and :260 were checked. Admin center: all 13 pages list the Keycloak calls, the Buzz or AgentVerse lines, and what AURORA writes. The OpenAPI anchors I checked are real (ev/keycloak-openapi.json:14698, 9795, 14248, 8878). This matches architecture.md:390 to 394 ("built on Keycloak, Buzz memberships, AgentVerse grants, and the settings service"). The Keycloak parts rest on documentation, and the rows say so.
- S5: PASS. Of the 10 covered rows I drew 6 at random: terminal, store, backups, updates, flows, and mcp. All 6 reproduce: prove.py gave PROVEN 1/1 for each, I opened every cited path:line by hand, and the routes, handlers, and effects match (for example native_pty_system at agentd/src/pty.rs:73, zfs snapshot at cloudd/src/backup.rs:148, and rollback_update at updates.rs:585). There are 978 store manifests, as stated. 6 of 6.
- S6: PASS. I ran gapfind.py with --roots and --reuse: GAPS covered=10 partial=30 missing=15 unsearched=0. There are 55 rows for the 55 features, none reported as not in the matrix, and the counts match the MASTER header and E0030.
- S7: PASS. I drew 8 rows at random: network, ask, gate, opcap, decide, agents, desktops, and airgap. Every cited path shows what its row claims. For example, the OpenAPI paths() list at cloudd/src/api.rs:37 holds exactly 33 handlers, gate_spike.sh run here printed CHECKS PASSED, updates upload carries a sha256 check, the Buzz member_role enum includes bot, and migration 0102 drops the agent owner foreign key. 0 of 8 wrong.

## Kill criteria

- A feature that no component provides and that cannot be built from outside by any route: not met. All 15 missing rows name an AURORA service built over public interfaces, and no row argues impossibility.
- AgentVerse cannot serve as the base: not met. Its licence is Apache-2.0 (AgentVerse-OS/LICENSE:2). The published binary ran on Linux here (E0027). The Incus and KVM hosting was not testable here, but the source shows it.

RESULT passed=6 total=7 killed=no
