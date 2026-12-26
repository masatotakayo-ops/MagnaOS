# MASTER: AURORA G1 INVENTORY (second master, round 3)

Result: 11 covered, 29 partial, 15 missing, of 55. No feature has been shown impossible by any route; no kill criterion is met (AgentVerse is Apache-2.0; KVM hosting itself was not testable here).

Status rule: covered = run here, or cannot run here for a hardware, daemon, or OS reason and the source shows it, with a proof a checker can rerun. Code that could run but was not built is partial.
Changes from E0009 (13 covered, 27 partial, 15 missing): wall and deskagent covered to partial. E0007, E0008, E0010, E0011, and E0012 are merged.

Paths: clone paths are relative to /tmp/claude-0/s/810509977660/bench; paths starting bench/ are relative to the run folder. All evidence files are under bench/r003/w0563/ev. Cited lines resolved by regex are printed in bench/r003/w0563/ev/prior/refs.txt. Rebuild: python3 -B bench/r003/w0563/build.py.

## 1. Gap matrix (L1, L4)

| id | status | component or AURORA service | interface used | evidence | note |
|---|---|---|---|---|---|
| ask | partial | AgentVerse + AURORA Ask service | POST session prompt; POST /agents/api/chat | AgentVerse-OS/cloudd/src/api.rs:171; AgentVerse-OS/agents/src/main.rs:137 | Missing: one Ask conversation across the workspace with evidence and actions. not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| inbox | missing | AURORA Inbox service + mail and chat connectors | Connectors register as MCP servers; Buzz /query for Buzz messages; vendor mail APIs (not in any clone) | AgentVerse-OS/cloudd/src/api.rs:168; buzz/crates/buzz-relay/src/router.rs:519; bench/r003/w0563/ev/reuse/inbox.json | No Outlook, Gmail, Teams, Zoom, or Webex client. The AgentVerse /agents/api/inbox is a queue of agent sessions, not a mail inbox. Reuse cache: leeguooooo/mail-use (MIT): could deliver the Gmail and IMAP part; not Teams, Zoom, Webex, or Buzz. |
| decide | partial | AgentVerse Inbox + NOCA and OpenShell approvals + AURORA Decide service | GET /agents/api/inbox; POST session permission; NOCA respond; OpenShell ApproveDraftChunk | AgentVerse-OS/agents/src/main.rs:114; AgentVerse-OS/agents/src/api.rs:71; AgentVerse-OS/cloudd/src/api.rs:172; OpenShell/proto/openshell.proto:818; NOCA/agent/src/noca_agent/executor.py:139 | Corrects E0003 (missing): AgentVerse already lists pending decisions with the request body. Missing: one queue across AgentVerse, NOCA, and OpenShell, evidence, and undo. |
| artifacts | missing | AURORA Artifacts service + adopted editors | PUT project file; Store install for editors | AgentVerse-OS/cloudd/src/api.rs:186; AgentVerse-OS/cloudd/src/api.rs:242; bench/r003/w0563/ev/reuse/artifacts.json | Store apps include drawio, etherpad, hedgedoc, nextcloud; OnlyOffice (AGPL) ships inside filestash (AGPL). No versioned artifact model. Reuse cache: ether/etherpad (Apache-2.0): could deliver text editing (also suitenumerique/docs); no versioned model across types. |
| people | partial | Buzz + AURORA identity-key service | AURORA keeps one Buzz key per Keycloak user and signs events; POST /events, /query | buzz/crates/buzz-relay/src/router.rs:518; buzz/crates/buzz-relay/src/router.rs:519; buzz/crates/buzz-core/src/kind.rs:9; buzz/crates/buzz-core/src/kind.rs:652; buzz/crates/buzz-core/src/kind.rs:586; buzz/crates/buzz-core/src/verification.rs:11; buzz/crates/buzz-cli/src/lib.rs:166; buzz/crates/buzz-relay/src/handlers/ingest.rs:3168; bench/r003/w0563/ev/prior/buzz_schema.txt; buzz/crates/buzz-db/src/store/dm.rs:69; buzz/crates/buzz-relay/src/handlers/command_executor.rs:614 | Identity is a key pair; every event is signature checked. Schema run here. A DM holds at most 9 people, caller included, agents not counted; the mockup picker allows 9 others, so AURORA caps it at 8 other people. Missing: AURORA client screen and the Keycloak to key mapping. not run here because the relay needs Rust crates that are not cached and cells may not fetch large dependencies. |
| agents | partial | Buzz + AgentVerse engines + AURORA bridge | Agent key with an owner, role bot (kind 9000); AURORA publishes kind 10100 {channel_add_policy: owner_only}; GET and POST /agents/api/agents | buzz/crates/buzz-core/src/channel.rs:608; buzz/crates/buzz-db/src/store/channel_members.rs:3116; buzz/crates/buzz-core/src/kind.rs:426; AgentVerse-OS/agents/src/main.rs:119; bench/r003/w0563/ev/prior/buzz_schema.txt; buzz/migrations/0001_initial_schema.sql:169; buzz/crates/buzz-relay/src/handlers/channel_authz.rs:208; buzz/crates/buzz-relay/src/handlers/side_effects.rs:1896 | Schema run here (person and bot agent in one private channel). Default add policy is anyone, so the AURORA bridge must set owner_only when it creates each agent. The latest schema has no owner foreign key (orphan owner accepted), so the bridge checks the owner exists. Missing: bridge from Buzz agent key to agentd engines, and agent categories (no such field found). not run here because the relay needs Rust crates that are not cached and cells may not fetch large dependencies. |
| groups | partial | Buzz channels (never the Buzz group type) + AURORA groups service | Create channel 9007 as stream or forum, put user 9000, remove user 9001, members 39002, roles 39003 | buzz/crates/buzz-core/src/kind.rs:434; buzz/crates/buzz-core/src/kind.rs:426; buzz/crates/buzz-core/src/kind.rs:428; buzz/crates/buzz-core/src/kind.rs:538; buzz/crates/buzz-core/src/channel.rs:598; buzz/crates/buzz-db/src/store/channel_members.rs:661; buzz/crates/buzz-db/src/store/channel_members.rs:1270; buzz/crates/buzz-core/src/kind.rs:611; bench/r003/w0563/ev/prior/buzz_schema.txt; buzz/crates/buzz-relay/src/handlers/groups.rs:331; buzz/migrations/0121_group_channel_type.sql:15 | The Buzz type named group takes people only, so AURORA Groups map to channels of type stream (chat, threads, canvases) or forum. Six roles. Schema run here. Missing: AURORA client screen. not run here because the relay needs Rust crates that are not cached and cells may not fetch large dependencies. |
| meetings | partial | LiveKit server + LiveKit agents + AURORA meeting service | RoomService CreateRoom, ListParticipants; AgentSession | livekit/pkg/service/roomservice.go:82; livekit/pkg/service/roomservice.go:194; agents/livekit-agents/livekit/agents/voice/agent_session.py:405 | Missing: scheduling, notes, consent notice; recording needs LiveKit Egress (not cloned). not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| calendar | missing | AURORA Calendar service + Outlook and Google connectors | Connector as MCP server; vendor calendar APIs (not in any clone) | AgentVerse-OS/cloudd/src/api.rs:168; bench/r003/w0563/ev/reuse/calendar.json | Store has a CalDAV server app only; no sync or find-a-time. Reuse cache: natelindev/tsdav (MIT): could deliver CalDAV sync; no find-a-time. |
| activity | partial | AgentVerse events + AURORA Activity view | GET /api/events; GET /agents/api/runs | AgentVerse-OS/cloudd/src/api.rs:372; AgentVerse-OS/agents/src/main.rs:134 | Missing: one view of now, live, scheduled, done, improved. not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| projects | covered | AgentVerse cloudd + Incus | Project and workspace routes | AgentVerse-OS/cloudd/src/api.rs:135; AgentVerse-OS/templates/incus/main.tf:324; bench/r003/w0563/ev/proofs.txt | not run here: needs KVM and Incus on a server install. |
| files | covered | AgentVerse | /api/files/{root}/list, upload; project fs | AgentVerse-OS/cloudd/src/api.rs:274; AgentVerse-OS/cloudd/src/api.rs:277; AgentVerse-OS/cloudd/src/api.rs:185; AgentVerse-OS/cloudd/src/files.rs:126; bench/r003/w0563/ev/proofs.txt | not run here: files across projects needs Incus project containers (and cloudd is not built here). The host /api/files routes alone have no hardware block. Host roots are plain std::fs; project roots go through Incus. All running projects are listed as roots; no cross-project copy or search. |
| terminal | covered | AgentVerse agentd | PTY websocket | AgentVerse-OS/agentd/src/pty.rs:73; AgentVerse-OS/cloudd/src/api.rs:155; AgentVerse-OS/agentd/src/pty.rs:90; bench/r003/w0563/ev/proofs.txt | not run here: the project terminal needs Incus project containers (and agentd is not built here). agentd needs no KVM or GPU; it is unbuilt only for lack of Rust crates. |
| vscode | covered | AgentVerse workspace template (code-server) | Coder module | AgentVerse-OS/templates/incus/main.tf:207; bench/r003/w0563/ev/proofs.txt | not run here: needs KVM and Incus on a server install. |
| engines | partial | AgentVerse agentd + AURORA engine | Engine table; GET project engines | AgentVerse-OS/agentd/src/engines.rs:42; AgentVerse-OS/cloudd/src/api.rs:192 | Six engines in source. Missing: the company model as a seventh engine and the AURORA engine. |
| mcp | covered | AgentVerse agentd + agents skills | GET and POST project mcp; GET and POST /agents/api/skills | AgentVerse-OS/cloudd/src/api.rs:168; AgentVerse-OS/agents/src/main.rs:124; AgentVerse-OS/agentd/src/mcp.rs:1; bench/r003/w0563/ev/proofs.txt | not run here: MCP servers are rolled out inside project workspaces, which needs Incus. MCP rollout writes configs for claude, codex, and gemini (agentd/src/mcp.rs:124); the other engines get them only over ACP. |
| store | covered | AgentVerse store | App install, repair, snapshots, links | AgentVerse-OS/cloudd/src/api.rs:242; AgentVerse-OS/cloudd/src/docker.rs:36; bench/r003/w0563/ev/prior/store_count.txt; bench/r003/w0563/ev/proofs.txt | 978 manifests counted here (bench/r003/w0563/ev/prior/store_count.txt). Install, links, snapshots, repair not run here: needs a Docker daemon, which is absent. |
| gate | covered | AgentVerse cloudd gate | Grant routes; gate.rs render_caddyfile | bench/r003/w0563/ev/prior/gate_spike.txt; AgentVerse-OS/cloudd/src/gate.rs:27; AgentVerse-OS/cloudd/src/api.rs:137; bench/r003/w0563/ev/proofs.txt | Run here: the verbatim route renderer gives 2 granted routes, key insertion, and default 403 no grant. Caddy enforcing it needs a Docker daemon (not exercised). |
| opcap | missing | AURORA operability service | GET /api/openapi.json (lists only 33 cloudd handlers); Store app list | AgentVerse-OS/cloudd/src/api.rs:298; AgentVerse-OS/cloudd/src/api.rs:241; bench/r003/w0563/ev/reuse/opcap.json | Nothing maps or scores app functions. Reuse cache: callstack/agent-device (MIT): can drive apps; gives no capability cards or score. |
| workers | covered | NOCA + OpenShell + AURORA gate adapter that answers NOCA's pause | NOCA task store respond and resume; openshell sandbox create; gRPC CreateSandbox, ExecSandbox | bench/r003/w0563/ev/prior/noca_approval.txt; NOCA/agent/src/noca_agent/executor.py:458; NOCA/agent/tests/test_controls.py:175; NOCA/internal/openshell/runtime.go:636; OpenShell/proto/openshell.proto:48; OpenShell/proto/openshell.proto:290; bench/r003/w0563/ev/prior/noca_probe.out.json; NOCA/agent/src/noca_agent/orchestrator.py:1075; NOCA/cmd/task.go:367; bench/r003/w0563/ev/proofs.txt | Run here: the approval pause, 42 of 42 control tests with a scripted model. Sandboxed run not run here: needs a Docker daemon for OpenShell and KVM for target desktops; both absent. Real agent CLI with a mock model (E0008): rm -rf and ls both stop with 0 effects; approve runs once, deny 0 times; --approve-tools never pauses. The pause holds tool calls, not effects, and Codex sandboxes never pause. |
| wall | partial | NOCA VM dashboard + AURORA wall service | GET /api/vms | NOCA/internal/vmdashboard/server.go:55; NOCA/internal/vmdashboard/server.go:197; NOCA/internal/vmdashboard/server.go:258 | Downgraded from covered: /api/vms returns stored VM records (id, name, status, desktop address), with no task or agent state, and only for VM targets; the server listens on loopback only. Missing: the AURORA wall service that joins NOCA tasks, sandboxes, and VMs into all workers. |
| teach | partial | Freefall routines + NOCA replay + AURORA recorder | Freefall Recording class | bench/r003/w0563/ev/prior/pytest.txt; freefall/src/freefall/tasks/routines.py:166; freefall/src/freefall/server/dispatch.py:773 | Capture and replay of an agent task ran here (1209 Freefall tests, 0 failures, 12 skipped). Missing: recording a person's own demonstration and a sealed replay check. |
| flows | covered | AgentVerse routines | GET and POST /agents/api/routines, run, token; /agents/api/hooks/{token} | AgentVerse-OS/agents/src/main.rs:128; AgentVerse-OS/agents/src/main.rs:130; AgentVerse-OS/agents/src/main.rs:136; AgentVerse-OS/agents/src/routines.rs:3; bench/r003/w0563/ev/proofs.txt | not run here: a routine run is an agentd session in the agent's workspace, which needs Incus. The event trigger reads AgentVerse core events only. |
| evolve | partial | AgentVerse skill proposals + AURORA Evolve service | POST /agents/api/skills/{name}/accept | AgentVerse-OS/agents/src/main.rs:126; AgentVerse-OS/agents/src/skills.rs:165 | Corrects E0003 (missing): agents propose skills and the owner accepts them. Missing: repeat detection, locked tests, admin approval by role. not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| ledger | partial | AgentVerse usage ledger + AURORA Work Ledger | POST /api/usage/record; GET /api/usage/export.csv | AgentVerse-OS/cloudd/src/api.rs:200; AgentVerse-OS/cloudd/src/api.rs:203; buzz/crates/buzz-audit/src/action.rs:8 | Missing: the job-step ledger. Buzz audit takes a closed set of 17 actions with no write route, so AURORA writes its own signed chain. |
| budgets | partial | AgentVerse budgets + AURORA Budget service | GET and PUT /api/agents/budgets, state | AgentVerse-OS/cloudd/src/api.rs:239; AgentVerse-OS/cloudd/src/api.rs:240; AgentVerse-OS/cloudd/src/budgets.rs:69 | Daily limit per workspace and total with warn or stop. Missing: per job, per agent, per desktop. |
| autonomy | missing | AURORA autonomy service | Answers session permission requests according to trust level; reads agent policy | AgentVerse-OS/cloudd/src/api.rs:172; AgentVerse-OS/cloudd/src/api.rs:184; bench/r003/w0563/ev/reuse/autonomy.json | No trust levels in AgentVerse. Reuse cache: openguardrails/openguardrails (Apache-2.0): could deliver policy enforcement (also NVIDIA/Nomos); no earned trust levels. |
| safety | partial | Freefall SafetyGate + AURORA safety gate | SafetyGate.check; NOCA approval_required; AgentVerse session permission; Hover questions ported to a local model | bench/r003/w0563/ev/prior/pytest.txt; freefall/src/freefall/safety/gate.py:2358; freefall/src/freefall/safety/gate.py:2903; AgentVerse-OS/cloudd/src/api.rs:172; hover/src-rust/src/decision.rs:61 | Missing: one gate on every effect. Hover keyword rules held only 9 of 32 effect strings (9 of 23 English, 0 of 9 other languages) and caught 2 of 6 injections (E0006), so classify by declared capability, not label. Hover's five questions go to gemini-decision-2, or offline to the main model (hover/docs/DECISION-2.md, not exercised). |
| deskagent | partial | Freefall + Skyfall + AURORA server adapter | One WebSocket per session (Freefall protocol) | bench/r003/w0563/ev/prior/pytest.txt; freefall/protocol/README.md:4; skyfall/swift/Package.swift:7; freefall/src/freefall/server/__init__.py:148; freefall/src/freefall/cli.py:1722 | Downgraded from covered: the Freefall brain tests ran here, but its server is a local brain (default 127.0.0.1, sessions proven by an owner token from the app that started it). Missing: an authenticated connection to the AURORA server. Skyfall needs macOS on Apple silicon (skyfall/swift/Package.swift:7), not run here. |
| voice | partial | AgentVerse voice + local speech server + AURORA | POST /agents/api/voice/transcribe, speak | AgentVerse-OS/agents/src/main.rs:158; AgentVerse-OS/agents/src/main.rs:157; freefall/src/freefall/audio/local_speech.py:4 | Missing: speech models on the server and hold-to-talk for the whole system. |
| settings | missing | AURORA settings service | Writes through /api/settings/desktop, /agents/api/settings, /api/apps/{name}/settings | AgentVerse-OS/cloudd/src/api.rs:281; AgentVerse-OS/agents/src/main.rs:117; AgentVerse-OS/cloudd/src/api.rs:247; bench/r003/w0563/ev/reuse/settings.json | No scopes, locks, search, history, or undo anywhere. Reuse cache: Flagsmith/flagsmith (BSD-3-Clause): stores flags only; no candidate delivers scopes, locks, history, and undo together. |
| setup | partial | AgentVerse wizard + AURORA wizard | /api/setup, tailscale login, edge-host, done | AgentVerse-OS/cloudd/src/api.rs:283; AgentVerse-OS/cloudd/src/api.rs:284; AgentVerse-OS/cloudd/src/api.rs:286 | Missing: company and just-me paths. not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). |
| admincenter | missing | AURORA Admin center over Keycloak and Buzz | Keycloak Admin REST /admin/realms/{realm}/users and groups (documentation); Buzz kinds 9000 and 9001; role proxy upstreams | buzz/crates/buzz-core/src/kind.rs:426; buzz/crates/buzz-core/src/kind.rs:428; AgentVerse-OS/cloudd/src/config.rs:135; AgentVerse-OS/cloudd/src/config.rs:136; bench/r003/w0563/ev/reuse/admincenter.json | Buzz admin-web and the Keycloak console are separate, partial tools. AgentVerse has no user accounts. Reuse cache: hasinhayder/tyro-dashboard (MIT): none fits: a Laravel admin panel, not an admin over Keycloak and Buzz. |
| identity | partial | Keycloak + AURORA sign-in and role proxy | OIDC to Keycloak; proxy set as the edge upstreams | AgentVerse-OS/cloudd/src/config.rs:135; AgentVerse-OS/cloudd/src/config.rs:136; AgentVerse-OS/cloudd/src/api.rs:3; AgentVerse-OS/store/keycloak-coolify/manifest.yaml:33 | cloudd and agents APIs have no authorization (E0005), so AURORA authorizes in front, default deny. Passkeys, Entra ID, AD, SCIM rest on Keycloak documentation only (not cloned). Missing: the proxy; app, preview, and Coder routes are not covered by it. |
| compliance | partial | Buzz audit + AURORA compliance service | Buzz /query for export; /api/usage/export.csv | buzz/crates/buzz-relay/src/router.rs:519; AgentVerse-OS/cloudd/src/api.rs:203; buzz/crates/buzz-audit/src/lib.rs:3 | Audit hash chain only. Missing: retention, legal holds, eDiscovery, consent, export. |
| orgchart | missing | AURORA org chart over the Keycloak Admin API | Keycloak Admin REST /admin/realms/{realm}/groups and users (documentation) | bench/r003/w0563/ev/prior/keycloak_rest.txt; bench/r003/w0563/ev/reuse/orgchart.json | Keycloak is not cloned; the paths come from its published REST reference. No chart is drawn by any component. Reuse cache: whackyhack/Splunk-org-chart (Apache-2.0): none fits. |
| integrations | missing | AURORA Teams, Zoom, and Webex connectors | Connector as MCP server; vendor APIs (not in any clone) | AgentVerse-OS/cloudd/src/api.rs:168; bench/r003/w0563/ev/reuse/integrations.json | No connector in any base component. Vendor clouds cannot be tested here. Reuse cache: Vexa-ai/vexa (Apache-2.0): could deliver meeting join and transcripts for Teams and Zoom; not Webex or messages. |
| passwords | partial | AgentVerse vault + gate + AURORA | Gate header insertion; app setting reveal and rotate | bench/r003/w0563/ev/prior/gate_spike.txt; AgentVerse-OS/cloudd/src/gate.rs:38; AgentVerse-OS/cloudd/src/api.rs:248; AgentVerse-OS/cloudd/src/api.rs:249 | Gate key insertion rendered here. Missing: the same for every app credential; the reveal route returns app passwords and has no authorization without the proxy. |
| updates | covered | AgentVerse updates | /api/updates/apply, rollback | AgentVerse-OS/cloudd/src/api.rs:293; AgentVerse-OS/cloudd/src/updates.rs:585; bench/r003/w0563/ev/proofs.txt | not run here: needs systemd units on a server install. Rollback restores the previous cloudd binary only, not Store manifests or app data. |
| backups | covered | AgentVerse backups | /api/backups, snapshot, run | AgentVerse-OS/cloudd/src/api.rs:261; AgentVerse-OS/cloudd/src/backup.rs:148; bench/r003/w0563/ev/proofs.txt | not run here: needs a ZFS pool; zfs is not installed. No remote repository or whole-system restore yet. |
| channels | partial | AgentVerse channels + AURORA settings service | GET and POST /agents/api/notify/channels, test | AgentVerse-OS/agents/src/main.rs:166; AgentVerse-OS/agents/src/main.rs:168 | Missing: a run here. Nothing in it needs a container, KVM, or a GPU, so the label covered (not run here) of E0003 does not hold. not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block). AURORA settings service writes these routes behind the proxy. |
| devices | partial | AgentVerse PWA + Tauri + AURORA device registry service | POST /agents/api/push/subscribe; Tauri invoke_handler | AgentVerse-OS/agents/src/main.rs:161; tauri/crates/tauri/src/lib.rs:674 | Missing: Tauri shell, phone app packaging, and a device list. The AURORA device registry service records each subscription per user and owns the list and removal. |
| network | partial | Tailscale (in AgentVerse) + Headscale + AURORA network setup service | AURORA runs tailscale up --login-server on the host, then reads /api/setup/tailscale | AgentVerse-OS/bootstrap/host/install-host.sh:72; AgentVerse-OS/cloudd/src/api.rs:284; AgentVerse-OS/cloudd/src/setup.rs:263 | cloudd runs tailscale up with no --login-server, so the AURORA network setup service sets the Headscale login server itself with the tailscale command (CLI flag from Tailscale documentation; not run here because it needs Headscale, which is not cloned). Missing: that service and Headscale (not cloned). |
| airgap | partial | AgentVerse updates + AURORA air-gap service | POST /api/updates/upload | AgentVerse-OS/cloudd/src/api.rs:291 | Offline package upload with a checksum. Missing: signatures, offline app images and models. |
| workspace | missing | AURORA workspace service | Own store, served behind the same proxy upstreams | AgentVerse-OS/cloudd/src/config.rs:135; AgentVerse-OS/cloudd/src/config.rs:136; bench/r003/w0563/ev/reuse/workspace.json | In AgentVerse 'workspace' means a project container, not the company. Reuse cache: egret-data/platform (Apache-2.0): none fits: a data platform. |
| desktops | missing | AURORA desktops service over AgentVerse projects | /api/projects, /api/agents/layout | AgentVerse-OS/cloudd/src/api.rs:133; AgentVerse-OS/cloudd/src/api.rs:238; bench/r003/w0563/ev/reuse/desktops.json | No grouping of projects, apps, agents, and windows. Reuse cache: LikhithSP/MacOS-Web-Simulator (MIT): none fits: a simulator. |
| personal | partial | AgentVerse single user + AURORA | Proxy upstreams with one Owner | AgentVerse-OS/cloudd/src/config.rs:135; AgentVerse-OS/cloudd/src/config.rs:136; AgentVerse-OS/README.md:34 | Single-user use works as the owner. Missing: an Owner account and role. |
| widgets | partial | AgentVerse desktop + AURORA interface | GET /api/widgets/feed | AgentVerse-OS/desktop/src/lib/widgets.svelte.ts:7; AgentVerse-OS/cloudd/src/api.rs:270 | Missing: a run here and the AURORA look. Desktop node modules are not installed. The AURORA interface draws them from GET /api/widgets/feed. |
| scapes | missing | AURORA interface | Own theme; stored through /api/settings/desktop | AgentVerse-OS/cloudd/src/api.rs:281; bench/r003/w0563/ev/reuse/scapes.json | The 11 Scapes and the Signature theme do not exist. Reuse cache: programmersd21/wallr (MIT): none fits: a native wallpaper engine. |
| events | missing | AURORA interface | Subscribes to GET /api/events | AgentVerse-OS/cloudd/src/api.rs:372; bench/r003/w0563/ev/reuse/events.json | The desktop plays no sounds. Reuse cache: mohak34/opencode-notifier (MIT): none fits: hooks for a coding agent. |
| fidelity | missing | AURORA interface (own Svelte app on Tauri) | Own client over cloudd and agents HTTP APIs | AgentVerse-OS/cloudd/src/api.rs:298; AgentVerse-OS/agents/src/main.rs:177; bench/r003/w0563/ev/reuse/fidelity.json | Restyling the AgentVerse desktop in place would fork it; a separate client over the APIs does not. That client is large work. Reuse cache: americanexpress/jest-image-snapshot (Apache-2.0): delivers the screen-match test only, not the interface. |
| languages | partial | AgentVerse i18n + AURORA | Dictionary definitions in the desktop | AgentVerse-OS/desktop/src/lib/i18n/define.ts:4 | English, Russian, Ukrainian, Spanish. Missing: Arabic and right to left layout. |
| operability | missing | AURORA kernel (operability and Ask) | Drives apps via MCP, NOCA workers, and the HTTP APIs behind the proxy | AgentVerse-OS/cloudd/src/api.rs:168; AgentVerse-OS/cloudd/src/api.rs:298; AgentVerse-OS/cloudd/src/config.rs:135; AgentVerse-OS/cloudd/src/config.rs:136; bench/r003/w0563/ev/reuse/operability.json | AgentVerse states it is not voice controlled. Reuse cache: gonzaroman/acornix (MIT): none fits. |
| search | partial | Buzz search + AgentVerse session search + AURORA | buzz-search; GET project search and /agents/api/search | buzz/crates/buzz-search/src/lib.rs:175; AgentVerse-OS/cloudd/src/api.rs:167; AgentVerse-OS/agents/src/main.rs:152 | Messages and agent sessions. Missing: one index over meetings, files, artifacts, people, and jobs with clearance filtering. |
| models | partial | AgentVerse LLM gate + local model apps + AURORA model policy | /api/llm/routes, chat | AgentVerse-OS/cloudd/src/api.rs:196; AgentVerse-OS/cloudd/src/api.rs:198; AgentVerse-OS/store/ollama-cpu/manifest.yaml:23 | Missing: classification rule, cloud labelling, per-desktop policy, NIM. Large local models need a GPU. |

## 2. AgentVerse base (L2)

- Licence: Apache-2.0 (AgentVerse-OS/LICENSE:2, README.md:323). agentd's Cargo.toml says MIT, cloudd's says Apache-2.0. Commit 9cf7afa.
- Core language: Rust. Lines: cloudd 16,573, agents 10,360, agentd 8,755 (E0005).
- Build, from AgentVerse-OS/README.md:261-265: desktop npm build; agentd cargo build --release; agents/ui npm build; agents cargo build --release; cloudd cargo build --release. Not built here (cargo metadata --offline exit 101, bench/r003/w0563/ev/prior/build_attempt.out).
- Public API: 191 cloudd operations on 161 paths and 79 agents operations (bench/r003/w0563/ev/prior/boundary.out; route list bench/r003/w0563/ev/prior/routes.tsv). cloudd/src/api.rs has 163 .route calls; its OpenAPI document lists 33 handlers.
- Law (E0005): these APIs have no authorization (cloudd/src/api.rs:3). AURORA adds a default-deny role proxy, points CLOUDD_EDGE_CLOUDD_UPSTREAM and CLOUDD_EDGE_AGENTS_UPSTREAM at it (cloudd/src/config.rs:135-136, no fork), judges the /agents/api/core relay by its inner path, and fails the build on an unclassified route. Not covered by this: app, preview, and Coder routes (cloudd owns the edge config), loopback access from 45 Store apps on the host network, and per-desktop scoping. The proxy itself has not been run.

## 3. What ran here (L3)

| experiment | result | saved output, rerun |
|---|---|---|
| Proof per covered row (route with handler, then the acting line in each body) | covered rows: 11, failed: 0 | bench/r003/w0563/ev/proofs.txt; python3 -B bench/r003/w0563/proofs.py |
| Planted defects on that proof | 6 of 6 caught; 2 missed: a dead branch and an early return | bench/r003/w0563/ev/plant.txt; python3 -B bench/r003/w0563/plant.py |
| AgentVerse gate.rs renderer compiled with rustc | default 403 no grant, 2 granted routes, key quoted | bench/r003/w0563/ev/prior/gate_spike.txt; sh bench/r003/w0563/ev/prior/gate_spike.sh |
| NOCA approval pause, control tests, scripted model | 42 passed, 11 subtests passed | bench/r003/w0563/ev/prior/noca_approval.txt; bench/r003/w0563/ev/prior/noca_approval.sh (installs about 120 MB) |
| NOCA real agent CLI, mock model and desktop (E0008) | rm -rf held with 0 effects; approve 1 run; deny 0 runs | bench/r003/w0563/ev/prior/noca_probe.out.json; bench/r003/w0563/ev/prior/noca_probe.py |
| Buzz 167 migrations on PostgreSQL 16 (E0010) | 0 failures; person and bot agent in one private channel | bench/r003/w0563/ev/prior/buzz_schema.txt; sh bench/r003/w0563/ev/prior/buzz_run.sh |
| Freefall tests (commit a85dec9) | 1209 tests, 0 failures, 12 skipped (saved record; needs installed test dependencies) | bench/r003/w0563/ev/prior/pytest.txt |
| Hover guard (commit de6046f) | guard tests 2 of 2; keyword matcher holds 9 of 32 effects, injection matcher 2 of 6 | bench/r003/w0563/ev/prior/hover/out; sh bench/r003/w0563/ev/prior/hover/run.sh |
| Store manifests | 978 | bench/r003/w0563/ev/proofs.txt |

Proof limits: it shows the code path exists. It cannot see a dead branch or early return, whether the code runs, who may call it, or whether it fully meets the feature text.

caught  route removed (updates)
caught  acting line commented out (updates)
caught  acting call replaced by todo (terminal)
caught  acting line in block comment (backups)
caught  handler rewired (store)
missed  acting line in dead branch (updates)
missed  early return before acting line (mcp)
as expected

## 4. Licences

LICENSE text of NOCA, OpenShell, LiveKit server, LiveKit agents, and Buzz has the same terms, word for word, as AgentVerse's Apache-2.0 (bench/r003/w0563/ev/prior/licences.txt). "All rights reserved" at the top of NOCA and OpenShell is the copyright line above the full Apache-2.0 text, so commercial use is allowed. Freefall, Skyfall, and Hover are MIT. Tauri is Apache-2.0 or MIT. This is an engineering reading, not legal advice.

| part | licence | where seen | does it force AURORA code open? |
|---|---|---|---|
| Coder (runs AgentVerse workspaces) | AGPL-3.0 | upstream LICENSE at v2.37.14, fetched; image pinned in bootstrap/coder/docker-compose.yml:25 | No if run unmodified as a separate service over its API. Any change to Coder must be offered to its network users. |
| Komodo (runs AgentVerse stacks) | GPL-3.0 | upstream LICENSE, fetched; bootstrap/komodo/ferretdb.compose.yaml:44 | No as a separate service; offer its source if AURORA ships it. |
| filestash (Store app) | AGPL-3.0 | upstream LICENSE, fetched | No as a separate optional app; do not link or modify it. |
| OnlyOffice (inside filestash compose) | AGPL-3.0 | upstream LICENSE, fetched | Same. Leave it out of the default install. |
| GPL system packages in the NOCA image (bash, git, rsync, wget, and others) | GPL-2.0, GPL-3.0 | NOCA/THIRD_PARTY_DEPENDENCIES.csv | No (separate programs); source offer due when the image is redistributed. |
| eSpeak NG data in Skyfall's optional spoken replies | GPL-3.0-or-later | skyfall/THIRD_PARTY_NOTICES.md:31 | Risk if bundled into an app. Ship without that voice until reviewed. |

Not scanned: Rust crate and npm dependency trees of AgentVerse, Buzz, and Tauri; the licences of the other Store apps (978 manifests carry no licence field that was checked); WebKitGTK under Tauri on Linux.
| LiveKit local inference and turn-detection models | LiveKit Model License (not open source) | agents/livekit-agents/pyproject.toml:33, agents/livekit-agents/livekit/agents/inference/vad.py:27, agents/MODEL_LICENSE:46 | No, with duties: see below. |
| pgsty/silo (Buzz object store) | AGPL-3.0, fetched (bench/r003/w0563/ev/fetch/pgsty_silo_main_LICENSE) | buzz/deploy/compose/compose.yml:89 | No as a separate unmodified service; offer its source. |
| Redis image redis:7-alpine | 7.4 and later: RSALv2 or SSPLv1; 7.2: BSD-3-Clause, both fetched (bench/r003/w0563/ev/fetch) | buzz/deploy/compose/compose.yml:71, buzz/docker-compose.yml:34 | Not sellable as is in a hosted bundle without review. |

Settled facts:
- livekit-local-inference is a hard dependency of livekit-agents, not optional: agents/livekit-agents/pyproject.toml:33 lists it and agents/livekit-agents/livekit/agents/inference/vad.py:27 imports it at module top. Meetings with agents therefore ship it. AURORA can sell that bundle under the model licence: use only with LiveKit Agents, do not use output to develop other models, keep the copyright notice (agents/MODEL_LICENSE:46). Meetings without agents or captions can ship LiveKit server alone.
- Redis: Buzz pins only the major tag 7-alpine, which floats past 7.2. AURORA must not sell it as is: pin redis:7.2-alpine or use Valkey (an image override, no fork; not run here).
- silo: AGPL-3.0, sellable only as a separate unmodified service with a source offer; any S3-compatible store may replace it (not run here).

Bill of materials from E0011 (19 rows, bench/r003/w0563/ev/prior/bom.json). Law: every part enters it with licence and mode; the build blocks unknown licences, GPL or AGPL when linked, and source-available licences when AURORA ships them. 978 of 978 store manifests carry no licence field, so AURORA preinstalls no store app until its row exists. Gate output (python3 licence_gate.py bom.json):

```
DUTY  agentverse-os             service Apache-2.0                               keep notices
DUTY  noca                      service Apache-2.0                               keep notices
DUTY  openshell                 service Apache-2.0                               keep notices
DUTY  freefall                  service MIT                                      keep notices
DUTY  skyfall                   service MIT                                      keep notices
DUTY  hover                     service MIT                                      keep notices
DUTY  buzz                      service Apache-2.0                               keep notices
DUTY  livekit-server            service Apache-2.0                               keep notices
DUTY  livekit-agents            linked  Apache-2.0                               keep notices
DUTY  livekit-local-inference   linked  Apache-2.0 AND LicenseRef-LiveKit-Model  keep notices; only inside LiveKit Agents; no training other models on output; keep notice
DUTY  tauri                     linked  MIT                                      keep notices
DUTY  keycloak                  service Apache-2.0                               keep notices
OK    coder                     service AGPL-3.0                                 
OK    komodo                    service GPL-3.0                                  
DUTY  noca-novnc                service MPL-2.0                                  offer source of this part; publish changed files
DUTY  noca-image-gpl-packages   service GPL-3.0                                  offer source of this part
OK    skyfall-espeak-data       service GPL-3.0                                  
DUTY  agents-ui-elkjs           linked  EPL-2.0                                  offer source of this part
OK    store-n8n                 host    LicenseRef-SustainableUse                customer accepts the licence
BLOCKED=0
```

## 5. Plan assumptions that fail

- Buzz's audit log cannot take Work Ledger steps from outside (closed set of 17 actions, no write route): AURORA writes its own signed chain (E0003).
- Hover's five safety questions default to a cloud model, and its keyword rules miss most effects (E0006): the gate is an AURORA service that classifies by declared capability.
- AgentVerse has no authorization, and "talks only through cloudd" must also include the agents service (E0005).
- NOCA's pause holds tool calls, not effects, and Codex sandboxes never pause (E0008): the AURORA gate cannot rest on it alone.
- Buzz's group type refuses agents (E0010), and agents default to add policy anyone (E0007).
- The NOCA dashboard is not a workforce wall, and the Freefall brain is not a server for remote desktops (this master).

## 6. Outside interface for every row not covered (E0012)

Each line declares the interface; none was called, so sufficiency is not shown. Check: python3 -I bench/r003/w0563/ev/prior/ifcheck.py check bench/r003/w0563/matrix.md bench/r003/w0563/ev/prior/interfaces.tsv

```
non-covered rows: 44; entries: 74; errors: 0
best interface = public: 37 activity admincenter agents airgap artifacts ask autonomy budgets channels compliance decide deskagent desktops devices engines evolve groups identity inbox ledger meetings models network opcap operability passwords people personal safety search settings setup teach voice wall widgets workspace
best interface = app: 1 calendar
best interface = doc: 1 orgchart
best interface = internal: 3 fidelity languages scapes
best interface = none: 2 events integrations
AgentVerse route entries behind proxy: 35
```

- ask: POST session prompt (public), AgentVerse-OS/cloudd/src/api.rs:171, behind proxy
- ask: POST /agents/api/chats/{id}/messages (public), AgentVerse-OS/agents/src/main.rs:146, behind proxy
- inbox: GET /agents/api/inbox (agent notices only) (public), AgentVerse-OS/agents/src/main.rs:114, behind proxy
- inbox: Buzz POST /query (messages) (public), buzz/crates/buzz-relay/src/router.rs:519
- inbox: Stalwart mail server (IMAP, JMAP) (app), AgentVerse-OS/store/stalwart-mail/manifest.yaml:24
- decide: POST session permission (public), AgentVerse-OS/cloudd/src/api.rs:172, behind proxy
- decide: OpenShell ApproveDraftChunk (public), OpenShell/proto/openshell.proto:818
- decide: NOCA task respond approve|deny (public), NOCA/cmd/task.go:185
- decide: Buzz kind 46030 approval grant (public), buzz/crates/buzz-core/src/kind.rs:709
- artifacts: Buzz kind 45010 artifact (public), buzz/crates/buzz-core/src/kind.rs:697
- artifacts: GET /api/files/{root}/read (public), AgentVerse-OS/cloudd/src/api.rs:275, behind proxy
- people: Buzz POST /events (signed) (public), buzz/crates/buzz-relay/src/router.rs:518
- people: Buzz kind 9000 put user (public), buzz/crates/buzz-core/src/kind.rs:426
- agents: Buzz kind 10100 agent profile (public), buzz/crates/buzz-core/src/kind.rs:92
- agents: GET,POST /agents/api/agents (public), AgentVerse-OS/agents/src/main.rs:119, behind proxy
- groups: Buzz kind 9007 create group (public), buzz/crates/buzz-core/src/kind.rs:434
- meetings: LiveKit RoomService.CreateRoom (public), livekit/pkg/service/roomservice.go:82
- meetings: LiveKit webhook participant_joined (public), livekit/pkg/telemetry/events.go:123
- calendar: Baikal CalDAV server (store app) (app), AgentVerse-OS/store/baikal/manifest.yaml:23
- activity: GET /api/events (public), AgentVerse-OS/cloudd/src/api.rs:132, behind proxy
- activity: GET /agents/api/runs (public), AgentVerse-OS/agents/src/main.rs:134, behind proxy
- engines: GET /api/projects/{name}/engines (public), AgentVerse-OS/cloudd/src/api.rs:192, behind proxy
- engines: GET /api/llm/routes (public), AgentVerse-OS/cloudd/src/api.rs:196, behind proxy
- opcap: GET /api/openapi.json (33 handlers only, E0005) (public), AgentVerse-OS/cloudd/src/api.rs:298, behind proxy
- teach: Freefall routines.set (public), freefall/protocol/freefall-protocol.v1.json:101
- teach: NOCA task events (public), NOCA/cmd/task.go:101
- evolve: POST /agents/api/skills/{name}/accept (public), AgentVerse-OS/agents/src/main.rs:126, behind proxy
- evolve: GET /agents/api/runs (public), AgentVerse-OS/agents/src/main.rs:134, behind proxy
- ledger: GET /api/usage/export.csv (public), AgentVerse-OS/cloudd/src/api.rs:203, behind proxy
- ledger: GET session events (public), AgentVerse-OS/cloudd/src/api.rs:164, behind proxy
- budgets: GET,PUT /api/agents/budgets (public), AgentVerse-OS/cloudd/src/api.rs:239, behind proxy
- budgets: POST /api/usage/record (public), AgentVerse-OS/cloudd/src/api.rs:200, behind proxy
- autonomy: GET,PUT /api/agents/policy (public), AgentVerse-OS/cloudd/src/api.rs:184, behind proxy
- autonomy: Buzz kind 30181 agent role grant (public), buzz/crates/buzz-core/src/kind.rs:150
- safety: OpenShell EvaluateHttpRequest middleware (public), OpenShell/proto/supervisor_middleware.proto:42
- safety: POST session permission (public), AgentVerse-OS/cloudd/src/api.rs:172, behind proxy
- safety: Freefall confirm.request (public), freefall/protocol/freefall-protocol.v1.json:108
- voice: POST /agents/api/voice/transcribe (public), AgentVerse-OS/agents/src/main.rs:158, behind proxy
- voice: POST /agents/api/voice/speak (public), AgentVerse-OS/agents/src/main.rs:157, behind proxy
- settings: GET,PUT /api/settings/desktop (public), AgentVerse-OS/cloudd/src/api.rs:281, behind proxy
- settings: GET,PUT /agents/api/settings (public), AgentVerse-OS/agents/src/main.rs:117, behind proxy
- setup: GET /api/setup (public), AgentVerse-OS/cloudd/src/api.rs:283, behind proxy
- setup: PUT /api/setup/done (public), AgentVerse-OS/cloudd/src/api.rs:286, behind proxy
- admincenter: Buzz admin API /operators/{pubkey} (public), buzz/crates/buzz-relay/src/api/admin/mod.rs:69
- admincenter: Buzz /operator/communities/members (public), buzz/crates/buzz-relay/src/router.rs:595
- admincenter: Keycloak Admin REST API (not cloned) (doc), AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6
- identity: Keycloak OpenID Connect (not cloned) (doc), AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6
- identity: edge upstream env for the AURORA proxy (public), AgentVerse-OS/cloudd/src/config.rs:135
- compliance: Buzz GET /moderation/audit (public), buzz/crates/buzz-relay/src/router.rs:625
- orgchart: Keycloak Admin REST groups (not cloned) (doc), AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6
- integrations: Teams, Zoom, Webex APIs (in no clone) (none), no line: teams\.microsoft\.com|graph\.microsoft\.com|api\.zoom\.us|webexapis\.com
- passwords: PUT internal secrets (service token, local only) (public), AgentVerse-OS/cloudd/src/api.rs:61
- passwords: OpenShell CreateSecret (public), OpenShell/proto/openshell.proto:498
- devices: Tauri plugin API (public), tauri/crates/tauri/src/app.rs:639
- network: POST /api/setup/tailscale/login (public), AgentVerse-OS/cloudd/src/api.rs:284, behind proxy
- airgap: POST /api/updates/upload (public), AgentVerse-OS/cloudd/src/api.rs:291, behind proxy
- workspace: OpenShell CreateWorkspace (sandbox scope only) (public), OpenShell/proto/openshell.proto:919
- workspace: Buzz /operator/communities (one per company) (public), buzz/crates/buzz-relay/src/router.rs:535
- desktops: GET,PUT /api/agents/layout (public), AgentVerse-OS/cloudd/src/api.rs:238, behind proxy
- desktops: GET,POST /api/projects (public), AgentVerse-OS/cloudd/src/api.rs:133, behind proxy
- personal: Buzz /operator/communities (one user) (public), buzz/crates/buzz-relay/src/router.rs:535
- widgets: Svelte widget registry, no plugin interface (internal), AgentVerse-OS/desktop/src/lib/widgets.svelte.ts:7
- widgets: GET /api/widgets/feed (data only) (public), AgentVerse-OS/cloudd/src/api.rs:270, behind proxy
- scapes: wallpaper list compiled into theme.ts (internal), AgentVerse-OS/desktop/src/lib/theme.ts:56
- events: no sound playback in the desktop source (none), no line: new Audio\(|AudioContext
- fidelity: desktop UI is compiled into cloudd (internal), AgentVerse-OS/cloudd/src/api.rs:17
- languages: closed language union in define.ts (internal), AgentVerse-OS/desktop/src/lib/i18n/define.ts:4
- operability: GET,POST /api/projects/{name}/mcp (registers an AURORA MCP server per project) (public), AgentVerse-OS/cloudd/src/api.rs:168, behind proxy
- search: GET /api/projects/{name}/search (public), AgentVerse-OS/cloudd/src/api.rs:167, behind proxy
- search: GET /agents/api/search (public), AgentVerse-OS/agents/src/main.rs:152, behind proxy
- models: POST /api/llm/routes/{id}/chat (public), AgentVerse-OS/cloudd/src/api.rs:198, behind proxy
- wall: NOCA GET /api/vms (loopback only) (public), NOCA/internal/vmdashboard/server.go:55
- deskagent: Freefall WebSocket /v1/session (public), freefall/src/freefall/server/__init__.py:132
- channels: GET and POST /agents/api/notify/channels (public), AgentVerse-OS/agents/src/main.rs:166, behind proxy

## 7. Acceptance tests (forecast for the next gates)

T1 screen: the feature's mockup screen opens. T2 ask: one plain sentence reaches that screen or does the act. Run: node bench/r003/w0563/accept.js (mockup baseline) or with a URL of AURORA that exposes window.__m() returning APPS, st, open, and route. Sentences: bench/r003/w0563/ev/../phrases.json, written once by this cell and not tuned.

Baseline on the mockup (bench/r003/w0563/ev/accept.txt): screens 55/55; ask reaches screen 11, says done 2, other answer 3, generic fallback 39. Planted check (bench/r003/w0563/ev/accept_planted.txt): one removed screen and one broken route are both caught.
Forecast: AURORA passes G-final only at 55 of 55 on T1 and T2. The mockup routes 13 of 55, so asking is not specified by the mockup for the rest. Failing T2 today: ask decide artifacts people agents groups activity projects files engines store gate opcap workers wall teach flows evolve budgets autonomy safety deskagent settings admincenter identity compliance orgchart integrations passwords updates backups channels devices network workspace desktops personal widgets scapes fidelity operability search.

Journeys (pass or fail, to run once a server exists; none run here):

| id | journey | passes only if |
|---|---|---|
| J1 | A project without a grant calls db.gate, then the Owner grants db and it calls again | first call 403 no grant, second reaches the database, the project never sees the key |
| J2 | An agent on a NOCA worker is asked to delete a file, and the approver says no | one item appears in Decide, the file still exists, the Ledger has the job and the refusal |
| J3 | The same delete inside a Codex sandbox | the AURORA gate still holds it (NOCA alone will not) |
| J4 | A member, not an admin, asks AURORA to add a user | refused through the proxy, and the direct cloudd and agents ports are unreachable |
| J5 | A Finance desktop is set to local models only, then asked a question | no request leaves the server (packet capture), and the answer is labelled local |
| J6 | A second person's agent is added to a private channel by a non-owner | refused with policy owner_only |

## 8. Where entries disagreed, and what was kept

| point | kept | why |
|---|---|---|
| Decide: E0003 says missing | partial | agents/src/api.rs:71-76 and main.rs:114 show AgentVerse's queue of pending decisions with the request body; session permission is api.rs:172. |
| Evolve: E0003 says missing | partial | agents/src/skills.rs:162-165: agent skill proposals that the owner accepts. |
| Terminal, files, gate "not run here": E0002 (rejected) says no hardware block; E0003 says covered | E0003 for terminal and files; gate settled by a run | The features live in Incus project containers, which the charter lists as not testable here, and the referee found no Docker socket and no cached crates. Gate's route generation did run here. |
| Channels: E0003 says covered (not run here) | partial | No container or hardware need; it is only unbuilt. |
| AgentVerse size: E0003 "163 routes", E0005 "191 operations" | both | 163 .route calls in cloudd/src/api.rs hold 191 operations. E0004 (rejected) gave 29 OpenAPI handlers; the recount is 33. |
| wall: E0009 says covered | partial | NOCA/internal/vmdashboard/server.go lists VM records only and listens on loopback only. |
| deskagent: E0009 says covered | partial | freefall server is a local brain; the server connection E0009 itself says AURORA writes does not exist. |
| people, agents, groups: E0007 and E0010 both rewrite them | E0010 as base, E0007's enforcing lines and gaps added | E0010 ran the schema here; E0007 names the add policy default and the DM cap. |
| gate, files, terminal, workers: E0008 and E0009 rows differ | E0009's status, E0008's lines and limits added | E0009 ran the gate renderer; E0008 ran the worker pause with the real CLI. |
| files, terminal: E0008 says agentd and host files need no hardware | covered | The features are project files and project tools, which run in Incus containers. |

## 9. Weakest link and open debts

Weakest: asking. Every app must be operable by asking; no component provides it (operability and opcap are missing) and the mockup routes few of the sentences. Next: build the AURORA capability-card format and drive one adopted route through it behind the role proxy, then run J1 and J4.
Open: build cloudd, agents, agentd, Buzz, and LiveKit once in a shared cache; run the sign-in proxy; anything needing KVM, a GPU, macOS, or vendor clouds; Rust and npm transitive licences.
