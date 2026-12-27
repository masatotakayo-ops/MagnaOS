# MASTER: AURORA G1 INVENTORY (round 5, desktop tools, settings split, archives merged)

Result: 10 covered, 30 partial, 15 missing, of 55. No feature has been shown impossible by any route; no kill criterion is met (AgentVerse is Apache-2.0; KVM hosting itself was not testable here). [lic: AgentVerse-OS/LICENSE:2] Licence gate: stock BLOCKED=2, with the Redis override BLOCKED=1 (NOCA service archives).

Status rule: covered = run here, or it cannot run here for a hardware, daemon, or OS reason and a source chain shows it. Code that could run but was not built is partial. A source chain shows the source does it; it is not a run.
Paths: ev/ is beside this file; clone paths are relative to /tmp/claude-0/s/810509977660/bench. Merged: E0009, E0007, E0008, E0010, E0011, E0012, E0014, E0015, E0017, E0022, then E0019, E0021, E0023, E0024, and E0020 (lint after each step: ev/steps.txt). Rerun outputs: ev/r5/.

## 1. Gap matrix (L1, L4)

| id | status | component or AURORA service | interface used | evidence | note |
|---|---|---|---|---|---|
| ask | partial | AgentVerse + AURORA Ask service | POST session prompt; POST /agents/api/chat. Checked: POST session prompt [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:171; POST /agents/api/chats/{id}/messages [public, behind proxy] AgentVerse-OS/agents/src/main.rs:146 | AgentVerse-OS/cloudd/src/api.rs:171; AgentVerse-OS/agents/src/main.rs:137; AgentVerse-OS/agents/src/main.rs:146 | Missing: one Ask conversation across the workspace with evidence and actions. not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| inbox | missing | AURORA Inbox service + mail and chat connectors | Connectors register as MCP servers; Buzz /query for Buzz messages; vendor mail APIs (not in any clone). Checked: GET /agents/api/inbox (agent notices only) [public, behind proxy] AgentVerse-OS/agents/src/main.rs:114; Buzz POST /query (messages) [public] buzz/crates/buzz-relay/src/router.rs:519; Stalwart mail server (IMAP, JMAP) [app] AgentVerse-OS/store/stalwart-mail/manifest.yaml:24 | AgentVerse-OS/cloudd/src/api.rs:168; buzz/crates/buzz-relay/src/router.rs:519; AgentVerse-OS/agents/src/main.rs:114; AgentVerse-OS/store/stalwart-mail/manifest.yaml:24; ev/reuse/inbox.json | No Outlook, Gmail, Teams, Zoom, or Webex client. The AgentVerse /agents/api/inbox is a queue of agent sessions, not a mail inbox. Reuse-first: mail-use (MIT), partial: IMAP and Gmail read, triage, send by CLI and MCP; mail only, no Teams, Zoom, Webex, or Buzz merge. [lic: run1:bench/reuse/repos/leeguooooo__mail-use/LICENSE:1] |
| decide | partial | AgentVerse Inbox + NOCA and OpenShell approvals + AURORA Decide service | GET /agents/api/inbox; POST session permission; NOCA respond; OpenShell ApproveDraftChunk. Checked: POST session permission [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:172; OpenShell ApproveDraftChunk [public] OpenShell/proto/openshell.proto:818; NOCA task respond approve or deny [public] NOCA/cmd/task.go:185; Buzz kind 46030 approval grant [public] buzz/crates/buzz-core/src/kind.rs:709 | AgentVerse-OS/agents/src/main.rs:114; AgentVerse-OS/agents/src/api.rs:71; AgentVerse-OS/cloudd/src/api.rs:172; OpenShell/proto/openshell.proto:818; NOCA/agent/src/noca_agent/executor.py:139; NOCA/cmd/task.go:185; buzz/crates/buzz-core/src/kind.rs:709 | Corrects E0003 (missing): AgentVerse already lists pending decisions with the request body. Missing: one queue across AgentVerse, NOCA, and OpenShell, evidence, and undo. |
| artifacts | missing | AURORA Artifacts service + adopted editors | PUT project file; Store install for editors. Checked: Buzz kind 45010 artifact [public] buzz/crates/buzz-core/src/kind.rs:697; GET /api/files/{root}/read [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:275 | AgentVerse-OS/cloudd/src/api.rs:186; AgentVerse-OS/cloudd/src/api.rs:242; buzz/crates/buzz-core/src/kind.rs:697; AgentVerse-OS/cloudd/src/api.rs:275; ev/reuse/artifacts.json | Store apps include drawio, etherpad, hedgedoc, nextcloud; OnlyOffice (AGPL) ships inside filestash (AGPL). No versioned artifact model. Reuse-first: etherpad (Apache-2.0), partial: versioned text documents only, no sheets, decks, or media. [lic: run1:bench/reuse/repos/ether__etherpad/LICENSE:1] [lic: upstream/onlyoffice.LICENSE:1, upstream/filestash.LICENSE:1] |
| people | partial | Buzz + AURORA people service | Signed events over relay /events and /query; kinds profile, DM open, presence; AURORA service calls buzz/crates/buzz-relay/src/router.rs:518. Checked: Buzz POST /events (signed) [public] buzz/crates/buzz-relay/src/router.rs:518; Buzz kind 9000 put user [public] buzz/crates/buzz-core/src/kind.rs:426 | ev/buzz_schema_output.txt; buzz/crates/buzz-core/src/verification.rs:11; buzz/crates/buzz-relay/src/handlers/ingest.rs:3168; buzz/crates/buzz-auth/src/nip42.rs:56; buzz/crates/buzz-relay/src/router.rs:518; buzz/crates/buzz-admin/src/main.rs:256; buzz/crates/buzz-relay/src/handlers/command_executor.rs:573; buzz/crates/buzz-relay/src/handlers/command_executor.rs:614; buzz/crates/buzz-relay/src/handlers/side_effects.rs:404; buzz/crates/buzz-relay/src/handlers/event.rs:1506; buzz/crates/buzz-db/src/store/dm.rs:69; buzz/crates/buzz-relay/src/handlers/command_executor.rs:612; ev/buzz_map.txt; ev/slot_interfaces.txt; buzz/crates/buzz-core/src/kind.rs:426; ev/buzz_bridge_result.txt | DMs hold at most 9 people, the caller included, and agents do not count, so the mockup picker must allow 8 other people (agents unlimited by this rule). Not run here: the relay needs Rust crates that are not cached. Missing: AURORA people service (Keycloak sign-in to Buzz key, key custody, client screen). E0017: the mockup DM picker must allow 8 others. |
| agents | partial | Buzz + AgentVerse engines + AURORA bridge | Buzz role bot via kind 9000; GET and POST /agents/api/agents. Checked: Buzz kind 10100 agent profile [public] buzz/crates/buzz-core/src/kind.rs:92; GET,POST /agents/api/agents [public, behind proxy] AgentVerse-OS/agents/src/main.rs:119 | ev/buzz_schema_output.txt; buzz/crates/buzz-cli/src/commands/agents.rs:945; buzz/crates/buzz-db/src/store/user.rs:319; buzz/crates/buzz-core/src/channel.rs:598; buzz/crates/buzz-cli/src/commands/channels.rs:1952; buzz/crates/buzz-sdk/src/builders.rs:869; buzz/crates/buzz-sdk/src/nip_oa.rs:268; buzz/schema/types/member_role.sql:1; buzz/crates/buzz-relay/src/handlers/channel_authz.rs:202; buzz/migrations/0001_initial_schema.sql:169; buzz/crates/buzz-relay/src/api/mod.rs:754; buzz/crates/buzz-core/src/channel.rs:627; buzz/crates/buzz-relay/src/handlers/event.rs:1598; buzz/crates/buzz-relay/src/handlers/side_effects.rs:1907; buzz/migrations/0102_drop_tenant_reference_fks.sql:65; ev/buzz_map.txt; buzz/crates/buzz-core/src/kind.rs:92; AgentVerse-OS/agents/src/main.rs:119; ev/buzz_bridge_result.txt | Agent has its own key and owner and joins a channel with role bot. Add policy defaults to anyone: the AURORA bridge holds each agent key and publishes kind 10100 with owner_only. The owner foreign key was dropped (migration 0102), so the bridge must check the owner exists. Schema run here; relay not run here because Rust crates are not cached. Missing: bridge to agentd engines, categories. E0017: the AURORA Bridge service key is recorded owner with policy owner_only and adds the agent after role and clearance checks. |
| groups | partial | Buzz channels + AURORA groups service | Relay events: create group 9007, put user 9000, remove user 9001; members 39002, roles 39003; AURORA service calls buzz/crates/buzz-core/src/kind.rs:426. Checked: Buzz kind 9007 create group [public] buzz/crates/buzz-core/src/kind.rs:434 | ev/buzz_schema_output.txt; buzz/crates/buzz-core/src/kind.rs:426; buzz/crates/buzz-core/src/kind.rs:428; buzz/crates/buzz-relay/src/handlers/side_effects.rs:2084; buzz/crates/buzz-relay/src/handlers/side_effects.rs:2460; buzz/crates/buzz-relay/src/handlers/side_effects.rs:3253; buzz/crates/buzz-core/src/channel.rs:415; buzz/crates/buzz-relay/src/handlers/groups.rs:331; buzz/migrations/0121_group_channel_type.sql:4; buzz/crates/buzz-relay/src/handlers/side_effects.rs:2984; buzz/crates/buzz-relay/src/handlers/ingest.rs:3696; buzz/crates/buzz-relay/src/handlers/side_effects.rs:2260; buzz/crates/buzz-relay/src/handlers/ingest.rs:4545; buzz/crates/buzz-core/src/channel.rs:598; buzz/crates/buzz-relay/src/handlers/ingest.rs:4745; buzz/crates/buzz-relay/src/handlers/ingest.rs:3232; buzz/crates/buzz-relay/src/handlers/ingest.rs:3839; buzz/crates/buzz-relay/src/handlers/side_effects.rs:2857; ev/buzz_map.txt; ev/slot_interfaces.txt; buzz/crates/buzz-core/src/kind.rs:434; ev/buzz_bridge_result.txt | Map an AURORA Group to a private Buzz channel of type stream (chat) or forum, never type group, which refuses agents. Threads, canvases, forum votes exist. Schema run here; relay not run here because Rust crates are not cached. Missing: AURORA groups service and client screen. E0017: classified channels must be private, because agents self-join open ones. |
| meetings | partial | LiveKit server + LiveKit agents + AURORA meeting service | RoomService CreateRoom, ListParticipants; AgentSession. Checked: LiveKit RoomService.CreateRoom [public] livekit/pkg/service/roomservice.go:82; LiveKit webhook participant_joined [public] livekit/pkg/telemetry/events.go:123 | livekit/pkg/service/roomservice.go:82; livekit/pkg/service/roomservice.go:194; agents/livekit-agents/livekit/agents/voice/agent_session.py:405; livekit/pkg/telemetry/events.go:123 | Missing: scheduling, notes, consent notice; recording needs LiveKit Egress (not cloned). not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| calendar | missing | AURORA Calendar service + Outlook and Google connectors | Connector as MCP server; vendor calendar APIs (not in any clone). Checked: Baikal CalDAV server (store app) [app] AgentVerse-OS/store/baikal/manifest.yaml:23 | AgentVerse-OS/cloudd/src/api.rs:168; AgentVerse-OS/store/baikal/manifest.yaml:23; ev/reuse/calendar.json | Store has a CalDAV server app only; no sync or find-a-time. Reuse-first: tsdav (MIT), partial: CalDAV client library; no Outlook or find-a-time. [lic: run1:bench/reuse/repos/natelindev__tsdav/LICENSE:1] |
| activity | partial | AgentVerse events + AURORA Activity view | GET /api/events; GET /agents/api/runs. Checked: GET /api/events [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:132; GET /agents/api/runs [public, behind proxy] AgentVerse-OS/agents/src/main.rs:134 | AgentVerse-OS/cloudd/src/api.rs:372; AgentVerse-OS/agents/src/main.rs:134; AgentVerse-OS/cloudd/src/api.rs:132 | Missing: one view of now, live, scheduled, done, improved. not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| projects | covered | AgentVerse cloudd + Incus | Project and workspace routes | AgentVerse-OS/cloudd/src/api.rs:135; AgentVerse-OS/templates/incus/main.tf:324; AgentVerse-OS/cloudd/src/api.rs:397; AgentVerse-OS/cloudd/src/service.rs:529; ev/proof/chains.txt | not run here: needs KVM and Incus on a server install. |
| files | covered | AgentVerse cloudd | /api/files/{root}/list, upload; project fs | AgentVerse-OS/cloudd/src/api.rs:274; AgentVerse-OS/cloudd/src/api.rs:277; AgentVerse-OS/cloudd/src/api.rs:185; AgentVerse-OS/cloudd/src/files.rs:130; AgentVerse-OS/cloudd/src/files.rs:103; AgentVerse-OS/cloudd/src/api.rs:988; AgentVerse-OS/cloudd/src/files.rs:126; AgentVerse-OS/cloudd/src/api.rs:1012; AgentVerse-OS/cloudd/src/files.rs:186; ev/proof/chains.txt | not run here: needs Incus, because files across projects are read and written through Incus project containers, and Incus is not on this machine. Host roots are plain std::fs; cloudd is not built here (Rust crates not cached). |
| terminal | covered | AgentVerse agentd | PTY websocket | AgentVerse-OS/agentd/src/pty.rs:73; AgentVerse-OS/cloudd/src/api.rs:155; AgentVerse-OS/agentd/src/pty.rs:72; AgentVerse-OS/agentd/src/main.rs:306; AgentVerse-OS/cloudd/src/api.rs:497; AgentVerse-OS/agentd/src/main.rs:121; AgentVerse-OS/agentd/src/main.rs:439; ev/proof/chains.txt | not run here: the feature is a terminal inside an Incus project container, and Incus is not on this machine. agentd itself needs no KVM or Docker but is not built here (Rust crates not cached). |
| vscode | partial | AgentVerse workspace template (code-server) | Coder module | AgentVerse-OS/templates/incus/main.tf:207; ev/proof/chains.txt; AgentVerse-OS/templates/incus/main.tf:5 | not run here: needs KVM and Incus on a server install. Downgraded to partial (E0014): code-server is only a remote module declaration here. Missing: code-server itself (not in any clone, not run). |
| engines | partial | AgentVerse agentd + AURORA engine | Engine table; GET project engines. Checked: GET /api/projects/{name}/engines [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:192; GET /api/llm/routes [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:196 | AgentVerse-OS/agentd/src/engines.rs:42; AgentVerse-OS/cloudd/src/api.rs:192; AgentVerse-OS/cloudd/src/api.rs:196 | Six engines in source. Missing: the company model as a seventh engine and the AURORA engine. |
| mcp | covered | AgentVerse agentd + agents skills | GET and POST project mcp; GET and POST /agents/api/skills | AgentVerse-OS/cloudd/src/api.rs:168; AgentVerse-OS/agents/src/main.rs:124; AgentVerse-OS/agentd/src/mcp.rs:1; AgentVerse-OS/cloudd/src/api.rs:711; AgentVerse-OS/agentd/src/main.rs:128; AgentVerse-OS/agentd/src/main.rs:756; AgentVerse-OS/agentd/src/mcp.rs:107; AgentVerse-OS/agents/src/skills.rs:141; ev/proof/chains.txt | not run here: MCP servers are rolled out inside project workspaces, which needs Incus. |
| store | covered | AgentVerse store | App install, repair, snapshots, links | AgentVerse-OS/cloudd/src/api.rs:242; AgentVerse-OS/cloudd/src/docker.rs:36; ev/store_count.txt; AgentVerse-OS/cloudd/src/api.rs:416; AgentVerse-OS/cloudd/src/service.rs:811; AgentVerse-OS/cloudd/src/service.rs:1853; AgentVerse-OS/cloudd/src/appdata.rs:320; AgentVerse-OS/cloudd/src/backup.rs:333; ev/proof/chains.txt; ev/proof/store.txt | 978 manifests counted here (ev/store_count.txt). Install, links, snapshots, repair not run here: needs a Docker daemon, which is absent. |
| gate | covered | AgentVerse cloudd gate | Grant routes; gate.rs render_caddyfile | ev/gate_spike.txt; AgentVerse-OS/cloudd/src/gate.rs:27; AgentVerse-OS/cloudd/src/api.rs:137; ev/proof/chains.txt; ev/proof/gate.txt | Run here: the verbatim route renderer gives 2 granted routes, key insertion, and default 403 no grant. Caddy enforcing it needs a Docker daemon (not exercised). Enforcement is a Caddy container on a macvlan over the Incus bridge (E0008): needs a Docker daemon and Incus. |
| opcap | missing | AURORA operability service | GET /api/openapi.json (lists only 33 cloudd handlers); Store app list. Checked: GET /api/openapi.json (33 handlers only, E0005) [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:298 | AgentVerse-OS/cloudd/src/api.rs:298; AgentVerse-OS/cloudd/src/api.rs:241; ev/reuse/opcap.json | Nothing maps or scores app functions. Reuse-first: agent-device (MIT), partial at most: drives apps on devices; no capability cards or score. [lic: run1:bench/reuse/repos/callstack__agent-device/LICENSE:1] |
| workers | covered | NOCA + OpenShell; AURORA gate adapter answers NOCA's pause | NOCA task store respond and resume; openshell sandbox create; gRPC CreateSandbox, ExecSandbox | ev/noca_approval.txt; NOCA/agent/src/noca_agent/executor.py:458; NOCA/agent/tests/test_controls.py:175; NOCA/internal/openshell/runtime.go:636; OpenShell/proto/openshell.proto:48; OpenShell/proto/openshell.proto:290; NOCA/agent/src/noca_agent/executor.py:527; NOCA/agent/src/noca_agent/orchestrator.py:1075; NOCA/internal/harnesscli/native.go:101; NOCA/internal/harnesscli/native.go:493; OpenShell/crates/openshell-server/src/grpc/sandbox.rs:4265; NOCA/cmd/task.go:367; ev/noca_probe.out.json; ev/noca_probe.py; NOCA/agent/src/noca_agent/executor.py:139; NOCA/internal/openshell/runtime.go:603; ev/proof/chains.txt; ev/proof/workers.txt; NOCA/internal/vmdashboard/server.go:57 | Approval pause run here (real agent CLI, mock model and desktop). Sandbox and desktop not run here: OpenShell needs Docker, Podman or virtualization (OpenShell/README.md:37), no daemon here; the NOCA target VM needs Multipass and /dev/kvm is absent. Limits: the pause is per tool call, not per effect; Codex sandboxes never pause. Watch is the noVNC proxy /ws/vm to the target VM (not run here); the screen is in that VM, not inside the OpenShell sandbox, which holds the agent (NOCA/README.md:32). |
| wall | partial | NOCA VM dashboard + AURORA wall service | GET /api/vms | NOCA/internal/vmdashboard/server.go:55; NOCA/internal/vmdashboard/server.go:197; ev/proof/chains.txt; NOCA/internal/vmdashboard/server.go:197; NOCA/internal/vmdashboard/server.go:258; NOCA/internal/vmdashboard/types.go:25; ev/r5/desk.txt | not run here: needs running target VMs (KVM). Lists target VMs only: VMView has six VM fields, none for worker, agent, task, or held state, which the mockup wall shows and counts; the dashboard listens on loopback. Downgraded to partial (E0013, E0014, E0024). Missing: the AURORA wall service that joins VM, sandbox, and task records. |
| teach | partial | Freefall routines + NOCA replay + AURORA recorder | Freefall Recording class. Checked: Freefall routines.set [public] freefall/protocol/freefall-protocol.v1.json:101; NOCA task events [public] NOCA/cmd/task.go:101 | ev/pytest.txt; freefall/src/freefall/tasks/routines.py:166; freefall/src/freefall/server/dispatch.py:773; freefall/protocol/freefall-protocol.v1.json:101; NOCA/cmd/task.go:101 | Capture and replay of an agent task ran here (1209 Freefall tests, 0 failures, 12 skipped). Missing: recording a person's own demonstration and a sealed replay check. |
| flows | covered | AgentVerse routines | GET and POST /agents/api/routines, run, token; /agents/api/hooks/{token} | AgentVerse-OS/agents/src/main.rs:128; AgentVerse-OS/agents/src/main.rs:130; AgentVerse-OS/agents/src/main.rs:136; AgentVerse-OS/agents/src/routines.rs:3; AgentVerse-OS/agents/src/routines.rs:1231; AgentVerse-OS/agents/src/routines.rs:1256; AgentVerse-OS/agents/src/routines.rs:568; AgentVerse-OS/agents/src/routines.rs:1051; ev/proof/chains.txt | not run here: a routine run is an agentd session in the agent's workspace, which needs Incus. |
| evolve | partial | AgentVerse skill proposals + AURORA Evolve service | POST /agents/api/skills/{name}/accept. Checked: POST /agents/api/skills/{name}/accept [public, behind proxy] AgentVerse-OS/agents/src/main.rs:126; GET /agents/api/runs [public, behind proxy] AgentVerse-OS/agents/src/main.rs:134 | AgentVerse-OS/agents/src/main.rs:126; AgentVerse-OS/agents/src/skills.rs:165; AgentVerse-OS/agents/src/main.rs:134 | Corrects E0003 (missing): agents propose skills and the owner accepts them. Missing: repeat detection, locked tests, admin approval by role. not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| ledger | partial | AgentVerse usage ledger + AURORA Work Ledger | POST /api/usage/record; GET /api/usage/export.csv. Checked: GET /api/usage/export.csv [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:203; GET session events [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:164 | AgentVerse-OS/cloudd/src/api.rs:200; AgentVerse-OS/cloudd/src/api.rs:203; buzz/crates/buzz-audit/src/action.rs:8; AgentVerse-OS/cloudd/src/api.rs:164 | Missing: the job-step ledger. Buzz audit takes a closed set of 17 actions with no write route, so AURORA writes its own signed chain. |
| budgets | partial | AgentVerse budgets + AURORA Budget service | GET and PUT /api/agents/budgets, state. Checked: GET,PUT /api/agents/budgets [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:239; POST /api/usage/record [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:200 | AgentVerse-OS/cloudd/src/api.rs:239; AgentVerse-OS/cloudd/src/api.rs:240; AgentVerse-OS/cloudd/src/budgets.rs:69; AgentVerse-OS/cloudd/src/api.rs:200 | Daily limit per workspace and total with warn or stop. Missing: per job, per agent, per desktop. |
| autonomy | missing | AURORA autonomy service | Answers session permission requests according to trust level; reads agent policy. Checked: GET,PUT /api/agents/policy [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:184; Buzz kind 30181 agent role grant [public] buzz/crates/buzz-core/src/kind.rs:150 | AgentVerse-OS/cloudd/src/api.rs:172; AgentVerse-OS/cloudd/src/api.rs:184; buzz/crates/buzz-core/src/kind.rs:150; ev/reuse/autonomy.json | No trust levels in AgentVerse. Reuse-first: openguardrails (Apache-2.0), partial: allow, deny, one-time approval policy for agent tool calls; earned trust levels not seen in its README. [lic: run1:bench/reuse/repos/openguardrails__openguardrails/LICENSE:1] |
| safety | partial | Freefall SafetyGate + AURORA safety gate | SafetyGate.check; NOCA approval_required; AgentVerse session permission; Hover questions ported to a local model. Checked: OpenShell EvaluateHttpRequest middleware [public] OpenShell/proto/supervisor_middleware.proto:42; POST session permission [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:172; Freefall confirm.request [public] freefall/protocol/freefall-protocol.v1.json:108 | ev/pytest.txt; freefall/src/freefall/safety/gate.py:2358; freefall/src/freefall/safety/gate.py:2903; AgentVerse-OS/cloudd/src/api.rs:172; hover/src-rust/src/decision.rs:61; OpenShell/proto/supervisor_middleware.proto:42; freefall/protocol/freefall-protocol.v1.json:108 | Missing: one gate on every effect. Hover keyword rules held only 9 of 32 effect strings (9 of 23 English, 0 of 9 other languages) and caught 2 of 6 injections (E0006), so classify by declared capability, not label. Hover's five questions go to gemini-decision-2, or offline to the main model (hover/docs/DECISION-2.md, not exercised). |
| deskagent | partial | Freefall (MCP, brain to client envelope) + Skyfall (MCP) + AURORA Device Bridge | Freefall MCP, 9 tools: observe, run_task, task_status, tasks, act, point, decide, stop, set_mode. Skyfall MCP over stdio, 9 tools: look, click, type, press, scroll, drag, open, screenshot, stop (table 1.1). Relay on the device: forwards only listed tools and one step line per gate decision; refuses freefall_run_task, point, decide, set_mode, and the point and task add lines inside freefall_act. Transport: loopback relay ws://127.0.0.1 /v1/session for Freefall, stdio client of Skyfall --mcp | ev/pytest.txt; freefall/protocol/README.md:4; freefall/src/freefall/server/__init__.py:132; freefall/src/freefall/server/__init__.py:295; freefall/clients/protocol/src/lib.rs:15; ev/proof/chains.txt; ev/proof/deskagent.txt; freefall/src/freefall/cli.py:1722; ev/r5/toolcheck.txt; ev/r5/spike.txt; skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:145; skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:160; skyfall/swift/Sources/SkyfallSession/AgentLink.swift:217; freefall/src/freefall/mcp/__init__.py:146; freefall/src/freefall/mcp/__init__.py:119; freefall/src/freefall/server/__init__.py:148; freefall/src/freefall/server/__init__.py:206; freefall/protocol/freefall-protocol.v1.json:68; ev/r5/desk_probe.txt; freefall/src/freefall/mcp/__init__.py:145; freefall/src/freefall/mcp/__init__.py:230; skyfall/swift/Sources/SkyfallSession/AgentLink.swift:19; skyfall/swift/Sources/SkyfallSession/AgentLink.swift:89; ev/r5/desk.txt; skyfall/swift/Sources/SkyfallApp/main.swift:33; skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:101; freefall/clients/core/src/transport.rs:54 | Run here: a Freefall MCP act call reached a mock desktop client through the brain (dry run); with no client the MCP server silently opened a session on the brain host. Skyfall has a callable MCP interface (source only). Missing: one AURORA Device Bridge per computer, one authenticated brain per person, and a connected-client check. Not run here: Skyfall needs macOS on Apple silicon. The relay check run here: 11 refused calls reached the app 0 times and 5 allowed calls arrived unchanged, but any same-user process can skip the relay (run_task over the socket was accepted). MCP returns a task id, not the step plan the architecture describes. Neither agent reaches the server as shipped: the Freefall Windows and Linux client rule refuses any brain that is not on the same machine (verbatim rule run here); the Mac app takes a wss URL (source only). A loopback relay to the real brain returned session.created with no sign-in asked, so the Bridge must add TLS and sign-in. Skyfall approvals are clicks on the Mac, so Decide cannot approve its steps. |
| voice | partial | AgentVerse voice + local speech server + AURORA | POST /agents/api/voice/transcribe, speak. Checked: POST /agents/api/voice/transcribe [public, behind proxy] AgentVerse-OS/agents/src/main.rs:158; POST /agents/api/voice/speak [public, behind proxy] AgentVerse-OS/agents/src/main.rs:157 | AgentVerse-OS/agents/src/main.rs:158; AgentVerse-OS/agents/src/main.rs:157; freefall/src/freefall/audio/local_speech.py:4 | Missing: speech models on the server and hold-to-talk for the whole system. |
| settings | missing | AURORA settings service over Keycloak and AgentVerse | Of 92 mockup settings, 8 are held today (Keycloak 5: name, email, passkey, passkeys for all, sign-in provider; AgentVerse 3: update channel, backup schedule, snapshots kept), 13 partly, 71 by nothing adopted. Table: ev/split.tsv | ev/split.tsv; AgentVerse-OS/cloudd/src/api.rs:281; AgentVerse-OS/cloudd/src/api.rs:260; AgentVerse-OS/cloudd/src/api.rs:289; AgentVerse-OS/agents/src/main.rs:117; AgentVerse-OS/cloudd/src/api.rs:247; ev/keycloak-openapi.json:14698; ev/keycloak-openapi.json:9795; ev/reuse/settings.json | Keycloak (documentation, not run): users, credentials, identity providers, realm policy. AgentVerse: two whole-server documents, backups, update channel, app environment settings; no scopes, locks, history, or undo. AURORA writes the store for 71 settings, the scope and lock rules, search, history, undo, and every write-through. 25 mockup source labels name an adopted component that does not hold the setting (10 AgentVerse, 6 LiveKit, 5 Tauri). Reuse-first: flagsmith (BSD-3-Clause), no for the whole feature. [lic: run1:bench/reuse/repos/Flagsmith__flagsmith/LICENSE.md:3] |
| setup | partial | AgentVerse wizard + AURORA wizard | /api/setup, tailscale login, edge-host, done. Checked: GET /api/setup [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:283; PUT /api/setup/done [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:286 | AgentVerse-OS/cloudd/src/api.rs:283; AgentVerse-OS/cloudd/src/api.rs:284; AgentVerse-OS/cloudd/src/api.rs:286 | Missing: company and just-me paths. not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| admincenter | missing | AURORA Admin center over Keycloak, Buzz, and AgentVerse | Keycloak Admin REST for 10 of 13 pages (users, organisations, groups, roles, authorization services, identity providers, sessions, events); Buzz and AgentVerse for 5. Table: ev/admin.tsv | ev/admin.tsv; ev/keycloak-openapi.json:14248; ev/keycloak-openapi.json:8878; ev/keycloak-openapi.json:13136; ev/keycloak-openapi.json:4100; ev/keycloak-openapi.json:9795; ev/keycloak-openapi.json:8182; ev/keycloak-openapi.json:199; buzz/crates/buzz-relay/src/router.rs:595; AgentVerse-OS/cloudd/src/api.rs:133; AgentVerse-OS/agents/src/main.rs:161; ev/reuse/admincenter.json | Keycloak parts rest on its published OpenAPI file (documentation, not run). Keycloak can hold the permission matrix through its authorization services; AURORA still pushes desktops, apps, agents, and data classes in and enforces at the proxy. No manager field (org chart) and no seat licence. AURORA writes all 13 screens, delegated admin per desktop, agent owners and budgets, device list, lock policies, compliance, and one audit trail. AgentVerse has no user accounts. Reuse-first: tyro-dashboard (MIT), no: a second user stack beside Keycloak. [lic: run1:bench/reuse/repos/hasinhayder__tyro-dashboard/LICENSE:1] |
| identity | partial | Keycloak + AURORA sign-in and role proxy | OIDC to Keycloak; proxy set as the edge upstreams. Checked: Keycloak OpenID Connect (not cloned) [doc] AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6; edge upstream env for the AURORA proxy [public] AgentVerse-OS/cloudd/src/config.rs:135 | AgentVerse-OS/cloudd/src/config.rs:135; AgentVerse-OS/cloudd/src/config.rs:136; AgentVerse-OS/cloudd/src/api.rs:3; AgentVerse-OS/store/keycloak-coolify/manifest.yaml:33; AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6 | cloudd and agents APIs have no authorization (E0005), so AURORA authorizes in front, default deny. Passkeys, Entra ID, AD, SCIM rest on Keycloak documentation only (not cloned). Missing: the proxy; app, preview, and Coder routes are not covered by it. |
| compliance | partial | Buzz audit + AURORA compliance service | Buzz /query for export; /api/usage/export.csv. Checked: Buzz GET /moderation/audit [public] buzz/crates/buzz-relay/src/router.rs:625 | buzz/crates/buzz-relay/src/router.rs:519; AgentVerse-OS/cloudd/src/api.rs:203; buzz/crates/buzz-audit/src/lib.rs:3; buzz/crates/buzz-relay/src/router.rs:625 | Audit hash chain only. Missing: retention, legal holds, eDiscovery, consent, export. |
| orgchart | missing | AURORA org chart over the Keycloak Admin API | Keycloak Admin REST /admin/realms/{realm}/groups and users (documentation). Checked: Keycloak Admin REST groups (not cloned) [doc] AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6 | ev/keycloak_rest.txt; AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6; ev/reuse/orgchart.json | Keycloak is not cloned; the paths come from its published REST reference. No chart is drawn by any component. Reuse-first: Splunk-org-chart (Apache-2.0), no: a Splunk dashboard demo. [lic: run1:bench/reuse/repos/whackyhack__Splunk-org-chart/LICENSE:1] |
| integrations | missing | AURORA Teams, Zoom, and Webex connectors | Connector as MCP server; vendor APIs (not in any clone). Checked: no interface in any base source (grep teams\.microsoft\.com or graph\.microsoft\.com or api\.zoom\.us or webexapis\.com) | AgentVerse-OS/cloudd/src/api.rs:168; ev/reuse/integrations.json | No connector in any base component. Vendor clouds cannot be tested here. Reuse-first: vexa (Apache-2.0), partial: meeting bots and transcripts for Teams and Zoom (and Meet); Webex only as a link keyword; no chat or mail. [lic: run1:bench/reuse/repos/Vexa-ai__vexa/LICENSE:1] |
| passwords | partial | AgentVerse vault + gate + AURORA | Gate header insertion; app setting reveal and rotate. Checked: PUT internal secrets (service token, local only) [public] AgentVerse-OS/cloudd/src/api.rs:61; OpenShell CreateSecret [public] OpenShell/proto/openshell.proto:498 | ev/gate_spike.txt; AgentVerse-OS/cloudd/src/gate.rs:38; AgentVerse-OS/cloudd/src/api.rs:248; AgentVerse-OS/cloudd/src/api.rs:249; AgentVerse-OS/cloudd/src/api.rs:61; OpenShell/proto/openshell.proto:498 | Gate key insertion rendered here. Missing: the same for every app credential; the reveal route returns app passwords and has no authorization without the proxy. |
| updates | covered | AgentVerse updates | /api/updates/apply, rollback | AgentVerse-OS/cloudd/src/api.rs:293; AgentVerse-OS/cloudd/src/updates.rs:585; AgentVerse-OS/cloudd/src/api.rs:292; AgentVerse-OS/cloudd/src/api.rs:1197; AgentVerse-OS/cloudd/src/updates.rs:550; ev/proof/chains.txt | not run here: needs a server install with systemd (this machine has none) to restart the service; apply and rollback file steps are in source. |
| backups | covered | AgentVerse backups | /api/backups, snapshot, run | AgentVerse-OS/cloudd/src/api.rs:261; AgentVerse-OS/cloudd/src/backup.rs:148; AgentVerse-OS/cloudd/src/api.rs:262; AgentVerse-OS/cloudd/src/api.rs:1174; AgentVerse-OS/cloudd/src/backup.rs:211; AgentVerse-OS/cloudd/src/backup.rs:144; ev/proof/chains.txt | not run here: needs a ZFS pool; zfs is not installed. No remote repository or whole-system restore yet. |
| channels | partial | AgentVerse channels + AURORA notification service | GET and POST /agents/api/notify/channels, test; AURORA service calls AgentVerse-OS/agents/src/main.rs:166. Checked:  | AgentVerse-OS/agents/src/main.rs:166; AgentVerse-OS/agents/src/main.rs:168; ev/slot_interfaces.txt | Missing: a run here. Nothing in it needs a container, KVM, or a GPU, so the label covered (not run here) of E0003 does not hold. not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| devices | partial | AgentVerse PWA + Tauri + AURORA device service | Push subscribe; Tauri invoke_handler; AURORA service calls AgentVerse-OS/agents/src/main.rs:161. Checked: Tauri plugin API [public] tauri/crates/tauri/src/app.rs:639 | AgentVerse-OS/agents/src/main.rs:161; tauri/crates/tauri/src/lib.rs:674; ev/slot_interfaces.txt; tauri/crates/tauri/src/app.rs:639 | Missing: Tauri shell, phone app packaging, and a device list. |
| network | partial | Tailscale + Headscale + AURORA network service | Installer and /api/setup/tailscale/login; AURORA service calls AgentVerse-OS/cloudd/src/api.rs:284. Checked: POST /api/setup/tailscale/login [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:284 | AgentVerse-OS/bootstrap/host/install-host.sh:72; AgentVerse-OS/cloudd/src/api.rs:284; ev/slot_interfaces.txt | Missing: Headscale (BSD-3-Clause, not cloned) and the air-gapped login server setting. [lic: upstream/headscale.LICENSE:6] |
| airgap | partial | AgentVerse updates + AURORA air-gap service | POST /api/updates/upload. Checked: POST /api/updates/upload [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:291 | AgentVerse-OS/cloudd/src/api.rs:291 | Offline package upload with a checksum. Missing: signatures, offline app images and models. |
| workspace | missing | AURORA workspace service | Own store, served behind the same proxy upstreams. Checked: OpenShell CreateWorkspace (sandbox scope only) [public] OpenShell/proto/openshell.proto:919; Buzz /operator/communities (one per company) [public] buzz/crates/buzz-relay/src/router.rs:535 | AgentVerse-OS/cloudd/src/config.rs:135; AgentVerse-OS/cloudd/src/config.rs:136; OpenShell/proto/openshell.proto:919; buzz/crates/buzz-relay/src/router.rs:535; ev/reuse/workspace.json | In AgentVerse 'workspace' means a project container, not the company. Reuse-first: platform (Apache-2.0), no: a multi-tenant data platform. [lic: run1:bench/reuse/repos/egret-data__platform/LICENSE:2] |
| desktops | missing | AURORA desktops service over AgentVerse projects | /api/projects, /api/agents/layout. Checked: GET,PUT /api/agents/layout [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:238; GET,POST /api/projects [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:133 | AgentVerse-OS/cloudd/src/api.rs:133; AgentVerse-OS/cloudd/src/api.rs:238; ev/reuse/desktops.json | No grouping of projects, apps, agents, and windows. Reuse-first: mcp-feedback-enhanced (MIT), no: unrelated search hit (feedback MCP server). [lic: run1:bench/reuse/repos/Minidoracat__mcp-feedback-enhanced/LICENSE:1] |
| personal | partial | AgentVerse single user + AURORA | Proxy upstreams with one Owner. | AgentVerse-OS/cloudd/src/config.rs:135; AgentVerse-OS/cloudd/src/config.rs:136; AgentVerse-OS/README.md:34 | Single-user use works as the owner. Missing: an Owner account and role. |
| widgets | partial | AgentVerse widget feed + AURORA widgets interface | GET /api/widgets/feed; AURORA service calls AgentVerse-OS/cloudd/src/api.rs:270. Checked: Svelte widget registry, no plugin interface [internal] AgentVerse-OS/desktop/src/lib/widgets.svelte.ts:7; GET /api/widgets/feed (data only) [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:270 | AgentVerse-OS/desktop/src/lib/widgets.svelte.ts:7; AgentVerse-OS/cloudd/src/api.rs:270; ev/slot_interfaces.txt | Missing: a run here and the AURORA look. Desktop node modules are not installed. |
| scapes | missing | AURORA interface | Own theme; stored through /api/settings/desktop. Checked: wallpaper list compiled into theme.ts [internal] AgentVerse-OS/desktop/src/lib/theme.ts:56 | AgentVerse-OS/cloudd/src/api.rs:281; AgentVerse-OS/desktop/src/lib/theme.ts:56; ev/reuse/scapes.json | The 11 Scapes and the Signature theme do not exist. Reuse-first: wallr (MIT), no: Wayland wallpaper daemon, not usable in the web or Tauri client. [lic: run1:bench/reuse/repos/programmersd21__wallr/LICENSE:1] |
| events | missing | AURORA interface | Subscribes to GET /api/events. Checked: no interface in any base source (grep new Audio\( or AudioContext) | AgentVerse-OS/cloudd/src/api.rs:372; ev/reuse/events.json | The desktop plays no sounds. Reuse-first: opencode-notifier (MIT), no: plugin for another tool. [lic: run1:bench/reuse/repos/mohak34__opencode-notifier/LICENSE:1] |
| fidelity | missing | AURORA interface (own Svelte app on Tauri) | Own client over cloudd and agents HTTP APIs. Checked: desktop UI is compiled into cloudd [internal] AgentVerse-OS/cloudd/src/api.rs:17 | AgentVerse-OS/cloudd/src/api.rs:298; AgentVerse-OS/agents/src/main.rs:177; AgentVerse-OS/cloudd/src/api.rs:17; ev/reuse/fidelity.json | Restyling the AgentVerse desktop in place would fork it; a separate client over the APIs does not. That client is large work. Reuse-first: jest-image-snapshot (Apache-2.0), test aid only: compares screenshots with the mockup; builds no interface. [lic: run1:bench/reuse/repos/americanexpress__jest-image-snapshot/LICENSE.txt:1] |
| languages | partial | AgentVerse i18n + AURORA | Dictionary definitions in the desktop. Checked: closed language union in define.ts [internal] AgentVerse-OS/desktop/src/lib/i18n/define.ts:4 | AgentVerse-OS/desktop/src/lib/i18n/define.ts:4 | English, Russian, Ukrainian, Spanish. Missing: Arabic and right to left layout. |
| operability | missing | AURORA kernel (operability and Ask) | Drives apps via MCP, NOCA workers, and the HTTP APIs behind the proxy. Checked: GET,POST /api/projects/{name}/mcp (registers an AURORA MCP server per project) [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:168 | AgentVerse-OS/cloudd/src/api.rs:168; AgentVerse-OS/cloudd/src/api.rs:298; AgentVerse-OS/cloudd/src/config.rs:135; AgentVerse-OS/cloudd/src/config.rs:136; ev/reuse/operability.json | AgentVerse states it is not voice controlled. Reuse-first: acornix (MIT), no: Android shortcuts app. [lic: run1:bench/reuse/repos/gonzaroman__acornix/LICENSE:1] |
| search | partial | Buzz search + AgentVerse session search + AURORA | buzz-search; GET project search and /agents/api/search. Checked: GET /api/projects/{name}/search [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:167; GET /agents/api/search [public, behind proxy] AgentVerse-OS/agents/src/main.rs:152 | buzz/crates/buzz-search/src/lib.rs:175; AgentVerse-OS/cloudd/src/api.rs:167; AgentVerse-OS/agents/src/main.rs:152 | Messages and agent sessions. Missing: one index over meetings, files, artifacts, people, and jobs with clearance filtering. |
| models | partial | AgentVerse LLM gate + local model apps + AURORA model policy | /api/llm/routes, chat. Checked: POST /api/llm/routes/{id}/chat [public, behind proxy] AgentVerse-OS/cloudd/src/api.rs:198 | AgentVerse-OS/cloudd/src/api.rs:196; AgentVerse-OS/cloudd/src/api.rs:198; AgentVerse-OS/store/ollama-cpu/manifest.yaml:23 | Missing: classification rule, cloud labelling, per-desktop policy, NIM. Large local models need a GPU. |

### 1.1 Desktop agent MCP tool lists (read from source; E0019, E0023, E0024)

| tool | kind | declared at | relay |
|---|---|---|---|
| Skyfall tool look | read | skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:160 | listed by the relay contract; gate decides |
| Skyfall tool click | ACT | skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:175 | listed by the relay contract; gate decides |
| Skyfall tool type | ACT | skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:182 | listed by the relay contract; gate decides |
| Skyfall tool press | ACT | skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:192 | listed by the relay contract; gate decides |
| Skyfall tool scroll | ACT | skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:201 | listed by the relay contract; gate decides |
| Skyfall tool drag | ACT | skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:211 | listed by the relay contract; gate decides |
| Skyfall tool open | ACT | skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:232 | listed by the relay contract; gate decides |
| Skyfall tool screenshot | read | skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:241 | listed by the relay contract; gate decides |
| Skyfall tool stop | ACT | skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:248 | listed by the relay contract; gate decides |
| freefall_observe | MCP | freefall/src/freefall/mcp/__init__.py:146 | forwarded |
| freefall_run_task | MCP | freefall/src/freefall/mcp/__init__.py:156 | refused |
| freefall_task_status | MCP | freefall/src/freefall/mcp/__init__.py:171 | forwarded |
| freefall_tasks | MCP | freefall/src/freefall/mcp/__init__.py:181 | forwarded |
| freefall_act | MCP | freefall/src/freefall/mcp/__init__.py:188 | forwarded |
| freefall_point | MCP | freefall/src/freefall/mcp/__init__.py:195 | refused |
| freefall_decide | MCP | freefall/src/freefall/mcp/__init__.py:208 | refused |
| freefall_stop | MCP | freefall/src/freefall/mcp/__init__.py:213 | forwarded |
| freefall_set_mode | MCP | freefall/src/freefall/mcp/__init__.py:218 | refused |

Skyfall was not run here (needs macOS). Freefall's real MCP server listed its 9 tools here. architecture.md:382 lists 7 Skyfall tools and omits drag and screenshot. MCP is local only: stdio, loopback, or a Unix socket.

### 1.2 Settings split between Keycloak, AgentVerse, and others (E0021)

Of 92 mockup settings: 8 held, 13 partly, 71 AURORA only (ev/split.tsv; Keycloak entries are documentation, not run).

| setting | holder | verdict | call or source line | what is missing |
|---|---|---|---|---|
| setting me.name | Keycloak | held | Keycloak doc: PUT /admin/realms/{realm}/users/{user-id} [UserRepresentation.firstName] | - |
| setting me.email | Keycloak | held | Keycloak doc: PUT /admin/realms/{realm}/users/{user-id} [UserRepresentation.email] | - |
| setting me.passkey | Keycloak | held | Keycloak doc: GET /admin/realms/{realm}/users/{user-id}/credentials; Keycloak doc: PUT /admin/realms/{realm}/users/{user-id}/execute-actions-email | enrol by required action; the user finishes it in the browser |
| setting me.theme | AgentVerse | partly | AgentVerse-OS/cloudd/src/api.rs:281; AgentVerse-OS/desktop/src/lib/theme.ts:2 | one document for the whole server, not per person |
| setting me.npush | AgentVerse | partly | AgentVerse-OS/agents/src/push.rs:48 | five event switches, one set for everyone |
| setting aur.model | AgentVerse | partly | AgentVerse-OS/agents/src/api.rs:137 | one default for everyone, not per person |
| setting aur.budget | AgentVerse | partly | AgentVerse-OS/agents/src/api.rs:175 | daily limit per scope, not per work order |
| setting desk.plant.clear | Keycloak | partly | Keycloak doc: PUT /admin/realms/{realm}/groups/{group-id} [GroupRepresentation.attributes] | stores an attribute only; AURORA enforces clearance |
| setting desk.finance.clear | Keycloak | partly | Keycloak doc: PUT /admin/realms/{realm}/groups/{group-id} [GroupRepresentation.attributes] | same |
| setting desk.personal.clear | Keycloak | partly | Keycloak doc: PUT /admin/realms/{realm}/groups/{group-id} [GroupRepresentation.attributes] | same |
| setting sys.upchan | AgentVerse | held | AgentVerse-OS/cloudd/src/api.rs:289 | - |
| setting sys.bk | AgentVerse | held | AgentVerse-OS/cloudd/src/api.rs:260; AgentVerse-OS/cloudd/src/backup.rs:29 | enabled, hourly, daily, weekly |
| setting sys.bkkeep | AgentVerse | held | AgentVerse-OS/cloudd/src/backup.rs:43 | - |
| setting sys.sso | Keycloak | held | Keycloak doc: POST /admin/realms/{realm}/identity-provider/instances; Keycloak doc: POST /admin/realms/{realm}/components | Entra ID and Google as identity providers; Active Directory as a user storage component |
| setting sys.engine | AgentVerse | partly | AgentVerse-OS/agents/src/api.rs:141 | simple chat route and model only |
| setting sys.dagent | Freefall | partly | freefall/src/freefall/config.py:237 | config on that computer, no server setter |
| setting sys.dmode | Freefall | partly | freefall/src/freefall/config.py:190; freefall/src/freefall/config.py:227; skyfall/swift/Sources/SkyfallSession/AgentTask.swift:17 | config on that computer, no server setter |
| setting sys.skymodel | Skyfall | partly | skyfall/config/models.lock:1 | pinned on the Mac; no server setter |
| setting ws.lang | Keycloak | partly | Keycloak doc: PUT /admin/realms/{realm} [RealmRepresentation.defaultLocale] | sign-in pages only, not the AURORA interface |
| setting signin.passkey | Keycloak | held | Keycloak doc: PUT /admin/realms/{realm} [RealmRepresentation.webAuthnPolicyPasswordlessPasskeysEnabled] | realm wide |
| setting share.guests | Buzz | partly | buzz/crates/buzz-core/src/channel.rs:287 | a guest member role per channel, not a sharing policy |

Admin center, 13 pages:

| page | Keycloak (documentation, not run) | AgentVerse or Buzz | AURORA writes |
|---|---|---|---|
| admin page overview | - | AgentVerse-OS/cloudd/src/api.rs:264 | page, approvals queue, device and budget cards |
| admin page people | Keycloak doc: GET /admin/realms/{realm}/users; Keycloak doc: POST /admin/realms/{realm}/users; Keycloak doc: PUT /admin/realms/{realm}/users/{user-id}; Keycloak doc: POST /admin/realms/{realm}/organizations/{org-id}/members/invite-user; Keycloak doc: POST /admin/realms/{realm}/users/{user-id}/logout; Keycloak doc: PUT /admin/realms/{realm}/users/{user-id} [UserRepresentation.enabled] | buzz/crates/buzz-relay/src/router.rs:582 | invite status, suspend that also stops the person's agents and sessions, leave flow |
| admin page roles | Keycloak doc: POST /admin/realms/{realm}/groups; Keycloak doc: POST /admin/realms/{realm}/roles; Keycloak doc: POST /admin/realms/{realm}/groups/{group-id}/role-mappings/realm; Keycloak doc: PUT /admin/realms/{realm}/users/{user-id}/groups/{groupId} | - | the five roles, delegated admin per desktop |
| admin page permissions | Keycloak doc: GET /admin/realms/{realm}/users/{user-id}/role-mappings; Keycloak doc: POST /admin/realms/{realm}/clients/{client-uuid}/authz/resource-server/resource; Keycloak doc: POST /admin/realms/{realm}/clients/{client-uuid}/authz/resource-server/policy; Keycloak doc: POST /admin/realms/{realm}/clients/{client-uuid}/authz/resource-server/policy/evaluate | - | the matrix screen, the list of desktops, apps, agents and data classes pushed in as resources, and enforcement at the AURORA proxy |
| admin page desktops | - | AgentVerse-OS/cloudd/src/api.rs:133 | desktops themselves, their model rule, their admins |
| admin page agents | - | AgentVerse-OS/agents/src/main.rs:117 | agent owners, trust levels, per-agent budgets |
| admin page devices | Keycloak doc: GET /admin/realms/{realm}/users/{user-id}/sessions; Keycloak doc: DELETE /admin/realms/{realm}/sessions/{session} | AgentVerse-OS/agents/src/main.rs:161 | device list, remote lock, app update |
| admin page policies | Keycloak doc: PUT /admin/realms/{realm} [RealmRepresentation.passwordPolicy] | - | policies that lock a setting for everyone |
| admin page signin | Keycloak doc: POST /admin/realms/{realm}/identity-provider/instances; Keycloak doc: POST /admin/realms/{realm}/components; Keycloak doc: PUT /admin/realms/{realm}/authentication/required-actions/{alias} | - | guided forms and a directory status view |
| admin page compliance | Keycloak doc: GET /admin/realms/{realm}/users/{user-id}/consents | - | retention, legal holds, eDiscovery, recording consent |
| admin page licences | Keycloak doc: GET /admin/realms/{realm}/users/count | - | seat count against a licence, usage view |
| admin page audit | Keycloak doc: GET /admin/realms/{realm}/admin-events; Keycloak doc: GET /admin/realms/{realm}/events; Keycloak doc: PUT /admin/realms/{realm}/events/config | - | one signed audit trail over all components, export |
| admin page orgchart | Keycloak doc: GET /admin/realms/{realm}/users; Keycloak doc: GET /admin/realms/{realm}/groups/{group-id}/children | - | the chart; Keycloak has no manager field, so AURORA defines a user attribute |

### 1.3 Eight-row re-check (E0024)

E0024 drew eight rows and found two faults: workers claimed Watch with no live-view line, and personal cited router.rs:535 for "one user", which that line does not say. Both fixes are in the matrix above. Its sample script, run on this file (ev/r5/sample.txt), prints:

```
sample mcp workers groups personal budgets settings activity agents
OK   mcp covered
OK   workers covered
OK   groups partial
OK   personal partial
OK   budgets partial
FAIL settings missing
OK   activity partial
OK   agents partial
rows failed 1/8, line references read 73
```

The script looks for the word settings on each settings citation and reads clone paths only, so the backups route, the update-channel route, and the ev/ files fail its word test. merge_check.py opens the two AgentVerse routes and finds what they claim; the Keycloak lines are path keys in the saved OpenAPI file (documentation, not run).

## 2. AgentVerse base (L2)

- Licence: Apache-2.0 (AgentVerse-OS/LICENSE:2). agentd's manifest says MIT (AgentVerse-OS/agentd/Cargo.toml:6), cloudd's says Apache-2.0 (AgentVerse-OS/cloudd/Cargo.toml:6). Commit 9cf7afa.
- Core language: Rust. Lines: cloudd 16,573, agents 10,360, agentd 8,755 (E0005).
- Build, from AgentVerse-OS/README.md:261-265: desktop npm build; agentd cargo build --release; agents/ui npm build; agents cargo build --release; cloudd cargo build --release. Not built here (cargo metadata --offline exit 101, ev/boundary/build_attempt.out).
- Public API: 191 cloudd operations on 161 paths and 79 agents operations (ev/boundary/boundary.out; route list ev/boundary/routes.tsv). cloudd/src/api.rs has 163 .route calls; its OpenAPI document lists 33 handlers.
- Law (E0005): these APIs have no authorization (cloudd/src/api.rs:3). AURORA adds a default-deny role proxy, points CLOUDD_EDGE_CLOUDD_UPSTREAM and CLOUDD_EDGE_AGENTS_UPSTREAM at it (cloudd/src/config.rs:135-136, no fork), judges the /agents/api/core relay by its inner path, and fails the build on an unclassified route. Not covered by this: app, preview, and Coder routes (cloudd owns the edge config), loopback access from 45 Store apps on the host network, and per-desktop scoping. The proxy itself has not been run.

## 3. What ran here (L3)

| experiment | result (read from the saved output) | rerun from this folder |
|---|---|---|
| NOCA control tests, scripted model, no VM | 42 passed, 11 subtests passed in 13.68s | sh ev/noca_approval.sh |
| NOCA approval pause, real agent CLI, mock model (E0008) | without approve-tools 0 effects until answered; approve runs once, deny never; approve-tools runs with no pause | ev/noca_probe.py (venv in its header); saved ev/noca_probe.out.json |
| AgentVerse gate.rs renderer compiled with rustc | CHECKS PASSED: 2 granted routes, key quoted into header, default 403 no grant (also with 0 grants) | sh ev/gate_spike.sh |
| Freefall protocol test | ..........                                                               [100%] | sh proofs.sh |
| Freefall tests and SafetyGate demo (saved) | SUMMARY {'tests': '1209', 'failures': '0', 'errors': '0', 'skipped': '12', 'time': '25.785'} | ev/pytest.txt, ev/gate_demo.txt |
| Hover matchers on 46 strings written after reading the rules (E0006) | 9 of 32 effects held, 2 of 6 injections caught; full judge() not run | sh ev/hover/run.sh |
| AgentVerse boundary contract (static) | all routes classified, deny by default, relay equivalent | python3 -I ev/boundary/boundary.py |
| Desktop tool chains from source (E0019) | broken chains: 0 | python3 toolcheck.py (sh rerun.sh) |
| Settings and Admin center split checks (E0021) | CHECKS 59, failed 0; SELFTEST caught 3 of 3 | sh rerun.sh |
| Closed tool list relay against the real Freefall MCP server (E0023) | 11 refused calls reach the app 0 times reached=0; bypass: same-user process starts a planner task without the relay | sh rerun.sh |
| Loopback relay to the real Freefall brain (E0024) | reply through relay: session.created (no owner proof, no password, no TLS was asked); REFUSE ws://192.0.2.2:51893/v1/session: the brain must be on | sh rerun.sh (needs a non-loopback address) |
| Buzz schema on PostgreSQL 16 (E0010) | 167 migrations, 0 failed; person and bot agent in one private channel; relay not run | sh ev/buzz_schema.sh |

## 4. Licences

Clone paths are under the bench clones. upstream/ paths are licence files fetched or saved from outside the clones (no clone holds them). This is an engineering reading, not legal advice.

### 4.0 The adopted components

| component | licence | licence file | manifest line | forces AURORA code open? |
|---|---|---|---|---|
| component AgentVerse OS | Apache-2.0 | AgentVerse-OS/LICENSE:2 | AgentVerse-OS/cloudd/Cargo.toml:6 | No |
| component NOCA | Apache-2.0 | NOCA/LICENSE:3 | NOCA/agent/pyproject.toml:12 | No |
| component OpenShell | Apache-2.0 | OpenShell/LICENSE:3 | OpenShell/Cargo.toml:13 | No |
| component Freefall | MIT | freefall/LICENSE:1 | freefall/pyproject.toml:10 | No |
| component Skyfall | MIT | skyfall/LICENSE:1 | no manifest field in the clone | No |
| component Hover | MIT | hover/LICENSE:1 | hover/package.json:4 | No |
| component Block Buzz | Apache-2.0 | buzz/LICENSE:1 | buzz/Cargo.toml:44 | No |
| component LiveKit server | Apache-2.0 | livekit/LICENSE:2 | no manifest field in the clone | No |
| component LiveKit agents | Apache-2.0 | agents/LICENSE:1 | agents/livekit-agents/pyproject.toml:10 | No |
| component Tauri | Apache-2.0 or MIT | tauri/LICENSE-APACHE-2.0:2, tauri/LICENSE-MIT:1 | tauri/Cargo.toml:44 | No |

NOCA and OpenShell start with 'All rights reserved' above the full Apache-2.0 text (NOCA/LICENSE:1, NOCA/LICENSE:3, OpenShell/LICENSE:1, OpenShell/LICENSE:3).

### 4.1 Copyleft parts NOCA installs or vendors

| part | licence (NOCA's own list) | installed or vendored at | duty |
|---|---|---|---|
| bash | GPL-3.0-or-later | NOCA/internal/sandboxpkg/assets/Dockerfile:16, NOCA/agent/Dockerfile:49 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:78] | offer source when the image ships |
| ca-certificates | MPL-2.0 AND GPL-2.0-or-later | NOCA/internal/sandboxpkg/assets/Dockerfile:17, NOCA/agent/Dockerfile:20 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:79] | offer source when the image ships |
| git | GPL-2.0-only | NOCA/internal/sandboxpkg/assets/Dockerfile:19, NOCA/3p_agents/codex/Dockerfile:10, NOCA/internal/vm/desktop.go:130 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:81] | offer source when the image ships |
| gnupg | GPL-3.0-or-later | NOCA/internal/sandboxpkg/assets/Dockerfile:20 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:82] | offer source when the image ships |
| iproute2 | GPL-2.0-or-later | NOCA/internal/sandboxpkg/assets/Dockerfile:21 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:83] | offer source when the image ships |
| iptables | GPL-2.0-only | NOCA/internal/sandboxpkg/assets/Dockerfile:22 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:84] | offer source when the image ships |
| procps | GPL-2.0-or-later AND LGPL-2.1-or-later | NOCA/internal/sandboxpkg/assets/Dockerfile:25, NOCA/agent/Dockerfile:49 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:87] | offer source when the image ships |
| rsync | GPL-3.0-or-later | NOCA/internal/sandboxpkg/assets/Dockerfile:27 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:89] | offer source when the image ships |
| util-linux | GPL-2.0-or-later LGPL-2.1-or-later BSD variants and public-domain components | NOCA/internal/sandboxpkg/assets/Dockerfile:28 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:90] | offer source when the image ships |
| wget | GPL-3.0-or-later | NOCA/internal/sandboxpkg/assets/Dockerfile:30 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:92] | offer source when the image ships |
| novnc | MPL-2.0 AND BSD-2-Clause AND BSD-3-Clause | NOCA/internal/vm/desktop.go:130 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:139] | installed on the user's VM from the distribution, not shipped by AURORA |
| python3-websockify | LGPL-3.0-only | NOCA/internal/vm/desktop.go:130 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:149] | installed on the user's VM from the distribution, not shipped by AURORA |
| gcc | GPL-3.0-or-later WITH GCC-exception-3.1 | NOCA/internal/vm/desktop.go:144 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:130] | installed on the user's VM from the distribution, not shipped by AURORA |
| make | GPL-3.0-or-later | NOCA/internal/vm/desktop.go:144 [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:137] | installed on the user's VM from the distribution, not shipped by AURORA |
| Canonical Multipass | GPL-3.0 | none [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:97] | no install line found in the clone: a host prerequisite, not shipped |
| noVNC (vendored, locally modified) | MPL-2.0 AND BSD-2-Clause AND BSD-3-Clause | NOCA/internal/vmdashboard/assets/vendor/novnc [lic: NOCA/THIRD_PARTY_DEPENDENCIES.csv:74, NOCA/third_party/licenses/vendor/noVNC/LICENSE.MPL-2.0:1, NOCA/third_party/licenses/vendor/noVNC/LICENSE.BSD-2-Clause:4] | publish changed MPL files |

These are separate programs or separate files, so none forces AURORA's code open. The list is the named apt or dnf packages, not everything the base images carry.

### 4.2 Other copyleft and restricted parts

| part | licence | pinned or named at | what it means |
|---|---|---|---|
| Coder | AGPL-3.0 | AgentVerse-OS/bootstrap/coder/docker-compose.yml:25 [lic: upstream/coder.LICENSE:1] | unmodified separate service; changes must be offered to network users |
| Komodo | GPL-3.0 | AgentVerse-OS/bootstrap/komodo/ferretdb.compose.yaml:44 [lic: upstream/komodo.LICENSE:1] | unmodified separate service; offer source if shipped |
| filestash (Store app) | AGPL-3.0 | AgentVerse-OS/store/filestash/compose.yaml:16 [lic: upstream/filestash.LICENSE:1] | optional app; do not link or modify |
| OnlyOffice (inside filestash) | AGPL-3.0 | AgentVerse-OS/store/filestash/compose.yaml:25 [lic: upstream/onlyoffice.LICENSE:1] | leave out of the default install |
| eSpeak NG data (Skyfall, optional) | GPL-3.0-or-later | skyfall notices [lic: skyfall/THIRD_PARTY_NOTICES.md:31] | ship without that voice until reviewed |
| elkjs (agents UI) | EPL-2.0 OR GPL-3.0-or-later | npm lock [lic: AgentVerse-OS/agents/ui/package-lock.json:4192] | take the EPL-2.0 choice; publish changes to it |
| LiveKit turn-detection models | LiveKit Model License | agents/README.md:335 [lic: agents/MODEL_LICENSE:1] | usable only with LiveKit Agents |
| n8n (Store app) | Sustainable Use License | AgentVerse-OS/store/n8n-2/compose.yaml:22 [lic: upstream/n8n.LICENSE:7] | do not ship or preinstall |
| pgsty/silo (Buzz stack) | AGPL-3.0 | buzz/deploy/compose/compose.yml:89 [lic: upstream/silo.LICENSE:1] | unmodified separate service; offer source |
| redis:7-alpine (Buzz compose) | RSALv2 or SSPLv1 (from 7.4) | buzz/deploy/compose/compose.yml:71 [lic: upstream/redis-7.4.LICENSE.txt:4, upstream/redis-7.4.LICENSE.txt:4] | BLOCKS: do not ship as is |
| Redis 7.2 or Valkey (AURORA override) | BSD-3-Clause | ev/redis.override.yml [lic: upstream/redis-7.2.COPYING:4, upstream/valkey-8.0.COPYING:3] | ship this instead |
| Redis 8.8 (Buzz Helm chart) | RSALv2, SSPL, or AGPL, user's choice | chart default [lic: upstream/redis-7.4.LICENSE.txt:4, upstream/redis-7.4.LICENSE.txt:4, upstream/redis-8.8.0.LICENSE.txt:4] | take AGPL as an unmodified service, or override |

### 4.3 Can AURORA sell the bundle as is?

- Not if the air-gapped bundle carries NOCA's v0.1.0 service archives: NOCA says its own licence does not set their outbound terms (NOCA/third_party/inventories/controllers/FULL_RELEASE_REVIEW.md:76), and they hold GPL-3.0 parts (4.5). Ship without them, or build them from source without those parts. [lic: NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:118]

- No, because of the Redis image in Buzz's compose file (buzz/deploy/compose/compose.yml:71). The override to 7.2 clears it (E0015: the needed commands and Lua scripts load on BSD Redis; the Buzz relay was not run). [lic: upstream/redis-7.2.COPYING:4]
- livekit-agents declares livekit-local-inference as a hard dependency (agents/livekit-agents/pyproject.toml:33); that package is Apache-2.0 AND the LiveKit Model License [lic: ev/upstream/livekit-local-inference.json:1, agents/MODEL_LICENSE:1, agents/LICENSE:1].
- It is removable without a fork (E0015, run there, not re-run here): a uv override drops it and a 20-line AURORA stub plus the silero VAD keeps an agent session working, losing the local end-of-turn model. [lic: upstream/silero-vad.LICENSE:1] silero VAD is MIT.
- The 978 Store manifests carry no licence field, so no Store app is preinstalled or bundled until it has a bill of materials row.

Not scanned: Rust, Go, npm, and most Python transitive dependencies, other Store apps, base images, and WebKitGTK under Tauri on Linux.

### 4.4 Licence gate (E0011)

Gate rule: the build blocks unknown licences, GPL or AGPL when linked, and source-available licences when AURORA ships them.
Result: stock: BLOCKED=2 on 23 rows; override: BLOCKED=1 on 23 rows (ev/licence_gate.out). The block left after the Redis override is the NOCA service archives (4.5).

### 4.5 NOCA service archives and agent image (E0020)

#### Agent image additions

37 of 101 packages are listed only as LicenseRef-Ubuntu, so the licence column of SUMMARY.csv does not show their terms. Each copyright file was read; the line below is the first that names GPL, LGPL, or MPL. A file can apply that term to part of the package only, so this is an upper bound. [lic: NOCA/third_party/licenses/ubuntu/adduser@3.137ubuntu1/copyright:19, NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:9, NOCA/third_party/inventories/agent-image/SUMMARY.csv:12]

| agent-image package | first copyleft term found | path:line |
|---|---|---|
| adduser | GPL | NOCA/third_party/licenses/ubuntu/adduser@3.137ubuntu1/copyright:19 |
| ca-certificates | GPL | NOCA/third_party/licenses/ubuntu/ca-certificates@20261130ubuntu0.24.04.1/copyright:13 |
| certifi | MPL-2.0 | NOCA/third_party/inventories/agent-image/SUMMARY.csv:12 |
| libgssapi-krb5-2 | GPL | NOCA/third_party/licenses/ubuntu/libgssapi-krb5-2@1.20.1-6ubuntu2.12/copyright:1248 |
| libk5crypto3 | GPL | NOCA/third_party/licenses/ubuntu/libgssapi-krb5-2@1.20.1-6ubuntu2.12/copyright:1248 |
| libkeyutils1 | GPL | NOCA/third_party/licenses/ubuntu/libkeyutils1@1.6.3-3build1/copyright:8 |
| libkrb5-3 | GPL | NOCA/third_party/licenses/ubuntu/libgssapi-krb5-2@1.20.1-6ubuntu2.12/copyright:1248 |
| libkrb5support0 | GPL | NOCA/third_party/licenses/ubuntu/libgssapi-krb5-2@1.20.1-6ubuntu2.12/copyright:1248 |
| libpython3-stdlib | GNU General Public | NOCA/third_party/licenses/ubuntu/python3@3.12.3-0ubuntu2.1/copyright:258 |
| libpython3.12-minimal | GPL | NOCA/third_party/licenses/ubuntu/python3.12-venv@3.12.3-1ubuntu0.18/copyright:554 |
| libpython3.12-stdlib | GPL | NOCA/third_party/licenses/ubuntu/python3.12-venv@3.12.3-1ubuntu0.18/copyright:554 |
| libreadline8t64 | GPL | NOCA/third_party/licenses/ubuntu/libreadline8t64@8.2-4build1/copyright:18 |
| libsqlite3-0 | GPL | NOCA/third_party/licenses/ubuntu/libsqlite3-0@3.45.1-1ubuntu2.12/copyright:13 |
| libssl3t64 | Artistic or GPL | NOCA/third_party/licenses/ubuntu/libssl3t64@3.0.13-0ubuntu3.18/copyright:54 |
| netbase | GPL | NOCA/third_party/licenses/ubuntu/netbase@6.4/copyright:13 |
| openssl | Artistic or GPL | NOCA/third_party/licenses/ubuntu/openssl@3.0.13-0ubuntu3.18/copyright:54 |
| python3 | GNU General Public | NOCA/third_party/licenses/ubuntu/python3@3.12.3-0ubuntu2.1/copyright:258 |
| python3-minimal | GNU General Public | NOCA/third_party/licenses/ubuntu/python3@3.12.3-0ubuntu2.1/copyright:258 |
| python3-pip | MPL | NOCA/third_party/licenses/ubuntu/python3-pip@24.0+dfsg-1ubuntu1.3/copyright:25 |
| python3-pip-whl | MPL | NOCA/third_party/licenses/ubuntu/python3-pip@24.0+dfsg-1ubuntu1.3/copyright:25 |
| python3-venv | GNU General Public | NOCA/third_party/licenses/ubuntu/python3@3.12.3-0ubuntu2.1/copyright:258 |
| python3-wheel | GPL | NOCA/third_party/licenses/ubuntu/python3-wheel@0.42.0-2/copyright:16 |
| python3.12 | GPL | NOCA/third_party/licenses/ubuntu/python3.12-venv@3.12.3-1ubuntu0.18/copyright:554 |
| python3.12-minimal | GPL | NOCA/third_party/licenses/ubuntu/python3.12-venv@3.12.3-1ubuntu0.18/copyright:554 |
| python3.12-venv | GPL | NOCA/third_party/licenses/ubuntu/python3.12-venv@3.12.3-1ubuntu0.18/copyright:554 |
| readline-common | GPL | NOCA/third_party/licenses/ubuntu/libreadline8t64@8.2-4build1/copyright:18 |
| sshpass | GPL | NOCA/third_party/licenses/ubuntu/sshpass@1.09-1/copyright:10 |

#### Service archives

NOCA resolves the latest service release when no version is given (NOCA/internal/vm/service_packages.go:161), and these records describe v0.1.0 only, so the version actually installed may differ. AURORA must pin the services version and record its licences.

| v0.1.0 service component | licence | path:line |
|---|---|---|
| at-spi2-core | LGPL-2.1-or-later | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:9 |
| dbus | AFL-2.1 OR GPL-2.0-or-later | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:13 |
| freetype | FTL OR GPL-2.0-or-later | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:16 |
| gcc-libstdc++ | GPL-3.0-or-later WITH GCC-exception-3.1 | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:17 |
| glib | LGPL-2.1-or-later; incorporated software notices | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:18 |
| gobject-introspection | LGPL-2.0-or-later; additional upstream notices | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:19 |
| graphite2 | LGPL-2.1-or-later; alternative MPL/GPL grants in COPYING | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:20 |
| libcap | BSD-3-Clause OR GPL-2.0-only | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:28 |
| libgcrypt | LGPL-2.1-or-later; additional LICENSES notices | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:31 |
| libgpg-error | LGPL-2.1-or-later | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:32 |
| readline | GPL-3.0-or-later | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:46 |
| systemd | LGPL-2.1-or-later; additional upstream notices | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:47 |
| util-linux-libblkid | LGPL-2.1-or-later | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:52 |
| util-linux-libmount | LGPL-2.1-or-later | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:53 |
| zstd | BSD-3-Clause OR GPL-2.0-only | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:57 |
| pyinstaller-bootloader | GPL-2.0-or-later WITH Bootloader-exception | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:58 |
| certifi | MPL-2.0 | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:78 |
| hypothesis | MPL-2.0 | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:103 |
| mouseinfo | GPL-3.0-or-later | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:118 |
| pygobject | LGPL-2.1-or-later | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:142 |
| python-xlib | LGPL-2.1-or-later | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:152 |
| self_cell | Apache-2.0 OR GPL-2.0-only | NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:245 |

Not verified in any clone (no licence line): Incus, Caddy, Tailscale, Headscale, and code-server. Under the gate they are unknown until a licence is recorded, and the bill of materials above has no row for them yet.

## 5. Plan assumptions that fail

- Buzz's audit log cannot take Work Ledger steps from outside (closed set of 17 actions, no write route): AURORA writes its own signed chain (E0003).
- Hover's five safety questions default to a cloud model, and its keyword rules miss most effects (E0006): the gate is an AURORA service that classifies by declared capability.
- AgentVerse has no authorization, and "talks only through cloudd" must also include the agents service (E0005).
- Buzz channel type group refuses agents, so AURORA Groups map to channels (section 1, ev/buzz_map.txt).
- NOCA's pause holds tool calls, not effects, and Codex sandboxes never pause (E0008).
- Skyfall has no session WebSocket like Freefall's; it serves MCP over stdio (corrects E0018 and the earlier text).
- Neither desktop agent reaches the server as shipped: AURORA writes the Device Bridge (E0024).
- A relay on the device is not a boundary against other processes of the same user (E0023).
- NOCA's dashboard lists VMs, not workers: AURORA writes the wall service (E0024).
- The mockup labels 25 settings with an adopted component that does not hold them (E0021).

## 6. Proof of covered rows

Run: sh proofs.sh (about 30 s). ROWS PROVEN 13/13. SELFTEST caught 54/54 planted defects. Limit: 21 of the 54 links only assert that one non-comment line matches (routes and declarations); the rest assert calls inside the named block. The table lists the 10 rows still covered; the script also runs the chains of the three downgraded rows, which show less than the feature text.

| n | covered row | source chain proven | first link | run output | rerun |
|---|---|---|---|---|---|
| 1 | projects | 4/4 | AgentVerse-OS/cloudd/src/api.rs:135 | source only | python3 prove.py projects |
| 2 | files | 6/6 | AgentVerse-OS/cloudd/src/api.rs:274 | source only | python3 prove.py files |
| 3 | terminal | 5/5 | AgentVerse-OS/cloudd/src/api.rs:155 | source only | python3 prove.py terminal |
| 4 | mcp | 7/7 | AgentVerse-OS/cloudd/src/api.rs:168 | source only | python3 prove.py mcp |
| 5 | store | 6/6 | AgentVerse-OS/cloudd/src/api.rs:242 | ev/proof/store.txt | python3 prove.py store |
| 6 | gate | 2/2 | AgentVerse-OS/cloudd/src/api.rs:137 | ev/proof/gate.txt | python3 prove.py gate |
| 7 | workers | 3/3 | NOCA/agent/src/noca_agent/executor.py:139 | ev/proof/workers.txt | python3 prove.py workers |
| 8 | flows | 6/6 | AgentVerse-OS/agents/src/main.rs:130 | source only | python3 prove.py flows |
| 9 | updates | 5/5 | AgentVerse-OS/cloudd/src/api.rs:292 | source only | python3 prove.py updates |
| 10 | backups | 4/4 | AgentVerse-OS/cloudd/src/api.rs:262 | source only | python3 prove.py backups |

## 7. Reuse-first candidates for the missing rows

One cloned candidate per row from run1/bench/reuse; verdicts come from a README reading, nothing was built or run.

| n | missing row | reuse-first candidate (ev/reuse/ID.json, clone under bench/reuse/repos) | licence | could it deliver? |
|---|---|---|---|---|
| 1 | inbox | leeguooooo mail-use | MIT | partial: IMAP and Gmail read, triage, send by CLI and MCP; mail only, no Teams, Zoom, Webex, or Buzz merge [lic: run1:bench/reuse/repos/leeguooooo__mail-use/LICENSE:1] |
| 2 | artifacts | ether etherpad | Apache-2.0 | partial: versioned text documents only, no sheets, decks, or media [lic: run1:bench/reuse/repos/ether__etherpad/LICENSE:1] |
| 3 | calendar | natelindev tsdav | MIT | partial: CalDAV client library; no Outlook or find-a-time [lic: run1:bench/reuse/repos/natelindev__tsdav/LICENSE:1] |
| 4 | opcap | callstack agent-device | MIT | partial at most: drives apps on devices; no capability cards or score [lic: run1:bench/reuse/repos/callstack__agent-device/LICENSE:1] |
| 5 | autonomy | openguardrails openguardrails | Apache-2.0 | partial: allow, deny, one-time approval policy for agent tool calls; earned trust levels not seen in its README [lic: run1:bench/reuse/repos/openguardrails__openguardrails/LICENSE:1] |
| 6 | settings | Flagsmith flagsmith | BSD-3-Clause | no for the whole feature: flags and remote config; scopes, locks, undo not checked [lic: run1:bench/reuse/repos/Flagsmith__flagsmith/LICENSE.md:3] |
| 7 | admincenter | hasinhayder tyro-dashboard | MIT | no: Laravel package with its own users, a second stack beside Keycloak [lic: run1:bench/reuse/repos/hasinhayder__tyro-dashboard/LICENSE:1] |
| 8 | orgchart | whackyhack Splunk-org-chart | Apache-2.0 | no: a Splunk dashboard demo [lic: run1:bench/reuse/repos/whackyhack__Splunk-org-chart/LICENSE:1] |
| 9 | integrations | Vexa-ai vexa | Apache-2.0 | partial: meeting bots and transcripts for Teams and Zoom (and Meet); Webex only as a link keyword; no chat or mail [lic: run1:bench/reuse/repos/Vexa-ai__vexa/LICENSE:1] |
| 10 | workspace | egret-data platform | Apache-2.0 | no: a multi-tenant data platform [lic: run1:bench/reuse/repos/egret-data__platform/LICENSE:2] |
| 11 | desktops | Minidoracat mcp-feedback-enhanced | MIT | no: unrelated search hit (feedback MCP server) [lic: run1:bench/reuse/repos/Minidoracat__mcp-feedback-enhanced/LICENSE:1] |
| 12 | scapes | programmersd21 wallr | MIT | no: Wayland wallpaper daemon, not usable in the web or Tauri client [lic: run1:bench/reuse/repos/programmersd21__wallr/LICENSE:1] |
| 13 | events | mohak34 opencode-notifier | MIT | no: plugin for another tool [lic: run1:bench/reuse/repos/mohak34__opencode-notifier/LICENSE:1] |
| 14 | fidelity | americanexpress jest-image-snapshot | Apache-2.0 | test aid only: compares screenshots with the mockup; builds no interface [lic: run1:bench/reuse/repos/americanexpress__jest-image-snapshot/LICENSE.txt:1] |
| 15 | operability | gonzaroman acornix | MIT | no: Android shortcuts app [lic: run1:bench/reuse/repos/gonzaroman__acornix/LICENSE:1] |

## 8. Where entries disagreed, and what was kept

| point | kept | why |
|---|---|---|
| Decide: E0003 says missing | partial | agents/src/api.rs:71-76 and main.rs:114 show AgentVerse's queue of pending decisions with the request body; session permission is api.rs:172. |
| Evolve: E0003 says missing | partial | agents/src/skills.rs:162-165: agent skill proposals that the owner accepts. |
| Terminal, files, gate "not run here": E0002 (rejected) says no hardware block; E0003 says covered | E0003 for terminal and files; gate settled by a run | The features live in Incus project containers, which the charter lists as not testable here, and the referee found no Docker socket and no cached crates. Gate's route generation did run here. |
| Channels: E0003 says covered (not run here) | partial | No container or hardware need; it is only unbuilt. |
| AgentVerse size: E0003 "163 routes", E0005 "191 operations" | both | 163 .route calls in cloudd/src/api.rs hold 191 operations. E0004 (rejected) gave 29 OpenAPI handlers; the recount is 33. |
| Gate row: E0008 (not run here) and E0009 (renderer run here) | E0009 plus E0008's reason | a run outranks a reading |
| DM cap: E0007 says at most 9 people, so cap the picker at 8; E0010 silent | people only, agents do not count | command_executor.rs filters agents out before the cap |
| Groups: E0009 maps to kind 9007 "create group"; E0010 to channels | E0010 | kind 9007 creates a channel; the channel type named group is people only |
| people, agents, groups rows: E0007 and E0010 both rewrite them | E0010 text with E0007's behaviour lines added | E0010 ran the schema; E0007 found the DM cap and add policy |

| Covered count: E0022 10-30-15, E0023 12-28-15, E0024 and E0020 11-29-15 | 10-30-15 | E0023 and E0024 were built on E0018, which lacked the E0014 vscode downgrade: templates/incus/main.tf:207 only declares a remote module, so vscode stays partial. |
| wall: E0021 and E0023 copies say covered | partial (E0014, E0024) | VMView (NOCA/internal/vmdashboard/types.go:25) has no worker, agent, or task field. |
| Desktop route: E0023 filters MCP calls, E0024 relays the session WebSocket | both, as one AURORA Device Bridge | They answer different questions. Inference, not tested: the E0023 filter reads MCP tool calls, so frames on the E0024 session relay would bypass it; the Bridge must gate both paths or use only MCP. |
| Desktop service name: E0019 device bridge, E0023 desk relay, E0024 Device Bridge | Device Bridge | one service on each computer |
| settings and admincenter: E0012 route list, E0021 split | E0021 | it covers all 92 settings and 13 pages and names what each holder lacks |
| Licence gate: E0022 BLOCKED=0 with the Redis override, E0020 BLOCKED=1 | E0020 row added | NOCA's own review says its licence does not set the archives' terms |

## 9. Limits and open debts

Nothing new was built: Buzz relay, cloudd, agents, agentd, and LiveKit still need one shared build. Source chains assert the named block contains the call; they do not execute it. Interfaces marked Checked declare the call; sufficiency is not tested. Rust and npm dependency licences are not scanned. Not rerun this round: the Keycloak and Buzz steps and the E0022 covered-row runs other than proofs.sh. The E0023 and E0024 relays are spikes with no TLS or sign-in; Skyfall and the Mac app were not run.
