#!/usr/bin/env python3
"""Build MASTER.md and refs.txt. Every clone citation is (path, regex): resolved to a line number here; a regex
that matches nothing stops the build, so no line number is typed by hand."""
import json, os, re, sys
W = os.path.dirname(os.path.abspath(__file__))
B = "/tmp/claude-0/s/810509977660/bench"
F = json.load(open(os.path.join(W, "../../spec/features.json")))
A, C, AG = "AgentVerse-OS/", "AgentVerse-OS/cloudd/src/", "AgentVerse-OS/agents/src/"
API, MAIN = C + "api.rs", AG + "main.rs"
BZ, FF, NA, OS_ = "buzz/crates/", "freefall/src/freefall/", "NOCA/agent/src/noca_agent/", "OpenShell/"
seen = {}
def ref(path, rx):
    lines = open(os.path.join(B, path), encoding="utf-8", errors="ignore").read().splitlines()
    for n, l in enumerate(lines, 1):
        if re.search(rx, l):
            seen[f"{path}:{n}"] = l.strip()[:150]
            return f"{path}:{n}"
    sys.exit(f"NO MATCH {path} {rx}")
def api(route): return ref(API, r'\.route\("' + re.escape(route) + '"')
def ag(route): return ref(MAIN, r'\.route\("' + re.escape(route) + '"')
RUNP, RUNG, RUNA = "bench/r001/w961d/ev/pytest.txt", "bench/r002/wf2fd/out/gate_spike.txt", "bench/r002/wf2fd/out/noca_approval.txt"

# Shared interfaces
PROXY = lambda: [ref(C+"config.rs", r"CLOUDD_EDGE_CLOUDD_UPSTREAM"), ref(C+"config.rs", r"CLOUDD_EDGE_AGENTS_UPSTREAM")]
INBOX = lambda: [ag("/agents/api/inbox"), ref(AG+"api.rs", r"^/// Inbox: pending decisions")]
PERM = lambda: api("/projects/{name}/sessions/{id}/permission")
EVENTS = lambda: ref(API, r'path = "/api/events"')
MCP = lambda: api("/projects/{name}/mcp")
WS = lambda: ref("buzz/crates/buzz-relay/src/router.rs", r'\.route\("/events"')
QUERY = lambda: ref("buzz/crates/buzz-relay/src/router.rs", r'\.route\("/query"')

R = {}
def row(i, st, comp, how, refs, note): R[i] = (st, comp, how, refs, note)
NB = "not built here: the Rust or Go dependencies are not cached and cells may not install large ones (no hardware block)"

row("ask","partial","AgentVerse + AURORA Ask service","POST session prompt; POST /agents/api/chat",[api("/projects/{name}/sessions/{id}/prompt"), ag("/agents/api/chat")],
    "Missing: one Ask conversation across the workspace with evidence and actions. "+NB+".")
row("inbox","missing","AURORA Inbox service + mail and chat connectors","Connectors register as MCP servers; Buzz /query for Buzz messages; vendor mail APIs (not in any clone)",[MCP(), QUERY()],
    "No Outlook, Gmail, Teams, Zoom, or Webex client. The AgentVerse /agents/api/inbox is a queue of agent sessions, not a mail inbox.")
row("decide","partial","AgentVerse Inbox + NOCA and OpenShell approvals + AURORA Decide service","GET /agents/api/inbox; POST session permission; NOCA respond; OpenShell ApproveDraftChunk",
    INBOX()+[PERM(), ref(OS_+"proto/openshell.proto", r"rpc ApproveDraftChunk"), ref(NA+"executor.py", r"^def needs_approval")],
    "Corrects E0003 (missing): AgentVerse already lists pending decisions with the request body. Missing: one queue across AgentVerse, NOCA, and OpenShell, evidence, and undo.")
row("artifacts","missing","AURORA Artifacts service + adopted editors","PUT project file; Store install for editors",[api("/projects/{name}/fs/file"), api("/apps/{name}/install")],
    "Store apps include drawio, etherpad, hedgedoc, nextcloud; OnlyOffice (AGPL) ships inside filestash (AGPL). No versioned artifact model.")
row("people","partial","Buzz + AURORA Bridge","Relay /events and /query; kinds profile 0, presence, DM open 41010 (at most 9 people, caller included; agents not counted)",
    [WS(), QUERY(), ref(BZ+"buzz-core/src/kind.rs", r"const KIND_DM_OPEN"), ref(BZ+"buzz-db/src/store/dm.rs", r"pub const MAX_DM_PEOPLE"), ref(BZ+"buzz-db/src/store/dm.rs", r"let direct = participants.len\(\) == 2"), ref(BZ+"buzz-core/src/verification.rs", r"^pub fn verify_event"), "bench/r003/w82bd/out/result.txt"],
    "Missing: AURORA client screen, key custody tied to the company sign-in, and the mockup picker cap (9 others) must become 8. "+NB+".")
row("agents","partial","Buzz + AgentVerse agents + AURORA Bridge","kind 10100 sets channel_add_policy owner_only; kind 9000 role bot signed by the AURORA service key; 1:1 DM 41010; GET and POST /agents/api/agents",
    [ref(BZ+"buzz-core/src/kind.rs", r"const KIND_AGENT_PROFILE: u32"), ref(BZ+"buzz-relay/src/handlers/channel_authz.rs", r"^pub fn decide_channel_add_policy"), ref(BZ+"buzz-db/src/store/dm.rs", r"let direct = participants.len\(\) == 2"), ref(BZ+"buzz-core/src/kind.rs", r"KIND_NIP29_PUT_USER: u32"), ag("/agents/api/agents"), "bench/r003/w82bd/out/result.txt"],
    "Missing: AURORA Bridge (holds each agent key, records the service key as owner before any add, sets owner_only, checks role and clearance, then adds) and categories. "+NB+".")
row("groups","partial","Buzz + AURORA Bridge","kind 9007 with channel_type stream or forum (never group); put 9000, remove 9001, members 39002, admins 39001; canvas 40100; forum post 45001",
    [ref(BZ+"buzz-core/src/kind.rs", r"KIND_NIP29_CREATE_GROUP: u32"), ref(BZ+"buzz-core/src/channel.rs", r"^pub enum ChannelType"), ref(BZ+"buzz-relay/src/handlers/groups.rs", r"const GROUP_PEOPLE_ONLY"), ref(BZ+"buzz-core/src/kind.rs", r"KIND_NIP29_PUT_USER: u32"), ref(BZ+"buzz-core/src/kind.rs", r"const KIND_CANVAS: u32"), ref(BZ+"buzz-core/src/kind.rs", r"const KIND_FORUM_POST: u32"), ref("buzz/NOSTR.md", r"Group roles \(kind:39003\)"), "bench/r003/w82bd/out/result.txt"],
    "Buzz type group is a people-only directory list (use it for sign-in groups such as Plant-Leads), not an AURORA Group. Kind 39003 is not emitted. Missing: AURORA client screen. "+NB+".")
row("meetings","partial","LiveKit server + LiveKit agents + AURORA meeting service","RoomService CreateRoom, ListParticipants; AgentSession",
    [ref("livekit/pkg/service/roomservice.go", r"RoomService\) CreateRoom"), ref("livekit/pkg/service/roomservice.go", r"RoomService\) ListParticipants"), ref("agents/livekit-agents/livekit/agents/voice/agent_session.py", r"^class AgentSession\(")],
    "Missing: scheduling, notes, consent notice; recording needs LiveKit Egress (not cloned). "+NB+".")
row("calendar","missing","AURORA Calendar service + Outlook and Google connectors","Connector as MCP server; vendor calendar APIs (not in any clone)",[MCP()],
    "Store has a CalDAV server app only; no sync or find-a-time.")
row("activity","partial","AgentVerse events + AURORA Activity view","GET /api/events; GET /agents/api/runs",[EVENTS(), ag("/agents/api/runs")],
    "Missing: one view of now, live, scheduled, done, improved. "+NB+".")
row("projects","covered","AgentVerse cloudd + Incus","Project and workspace routes",[api("/projects/{name}/workspace/start"), ref(A+"templates/incus/main.tf", r'resource "incus_instance" "workspace"')],
    "not run here: needs KVM and Incus on a server install.")
row("files","covered","AgentVerse","/api/files/{root}/list, upload; project fs",[api("/files/{root}/list"), api("/files/{root}/upload"), api("/projects/{name}/fs")],
    "not run here: files across projects needs Incus project containers (and cloudd is not built here). The host /api/files routes alone have no hardware block.")
row("terminal","covered","AgentVerse agentd","PTY websocket",[ref(A+"agentd/src/pty.rs", r"native_pty_system\(\)"), api("/projects/{name}/ptys/{id}/ws")],
    "not run here: the project terminal needs Incus project containers (and agentd is not built here).")
row("vscode","covered","AgentVerse workspace template (code-server)","Coder module",[ref(A+"templates/incus/main.tf", r'module "code-server"')],
    "not run here: needs KVM and Incus on a server install.")
row("engines","partial","AgentVerse agentd + AURORA engine","Engine table; GET project engines",[ref(A+"agentd/src/engines.rs", r'Engine \{ id: "'), api("/projects/{name}/engines")],
    "Six engines in source. Missing: the company model as a seventh engine and the AURORA engine.")
row("mcp","covered","AgentVerse agentd + agents skills","GET and POST project mcp; GET and POST /agents/api/skills",[MCP(), ag("/agents/api/skills"), ref(A+"agentd/src/mcp.rs", r"mcp\.json")],
    "not run here: MCP servers are rolled out inside project workspaces, which needs Incus.")
row("store","covered","AgentVerse store","App install, repair, snapshots, links",[api("/apps/{name}/install"), ref(C+"docker.rs", r"connect_with_unix"), "bench/r001/w961d/ev/store_count.txt"],
    "978 manifests counted here (bench/r001/w961d/ev/store_count.txt). Install, links, snapshots, repair not run here: needs a Docker daemon, which is absent.")
row("gate","covered","AgentVerse cloudd gate","Grant routes; gate.rs render_caddyfile",[RUNG, ref(C+"gate.rs", r"pub fn render_caddyfile"), api("/projects/{name}/grants")],
    "Run here: the verbatim route renderer gives 2 granted routes, key insertion, and default 403 no grant. Caddy enforcing it needs a Docker daemon (not exercised).")
row("opcap","missing","AURORA operability service","GET /api/openapi.json (lists only 33 cloudd handlers); Store app list",[api("/openapi.json"), api("/apps")],
    "Nothing maps or scores app functions.")
row("workers","covered","NOCA + OpenShell","NOCA task store respond and resume; openshell sandbox create; gRPC CreateSandbox, ExecSandbox",
    [RUNA, ref(NA+"executor.py", r"required = self\.approval_required\("), ref("NOCA/agent/tests/test_controls.py", r"def test_approval_executes_once"),
     ref("NOCA/internal/openshell/runtime.go", r'"sandbox", "create", "--name", id, "--from", image'), ref(OS_+"proto/openshell.proto", r"rpc CreateSandbox"), ref(OS_+"proto/openshell.proto", r"rpc ExecSandbox")],
    "Run here: the approval pause, 42 of 42 control tests with a scripted model. Sandboxed run not run here: needs a Docker daemon for OpenShell and KVM for target desktops; both absent.")
row("wall","covered","NOCA VM dashboard","GET /api/vms",[ref("NOCA/internal/vmdashboard/server.go", r'"/api/vms"')],
    "not run here: needs running target VMs (KVM). Shows VMs in a grid; AURORA restyles it.")
row("teach","partial","Freefall routines + NOCA replay + AURORA recorder","Freefall Recording class",[RUNP, ref(FF+"tasks/routines.py", r"^class Recording"), ref(FF+"server/dispatch.py", r"self\.recording\.acknowledge\(cmd, hit\)")],
    "Capture and replay of an agent task ran here (1209 Freefall tests, 0 failures, 12 skipped). Missing: recording a person's own demonstration and a sealed replay check.")
row("flows","covered","AgentVerse routines","GET and POST /agents/api/routines, run, token; /agents/api/hooks/{token}",[ag("/agents/api/routines"), ag("/agents/api/routines/{id}/run"), ag("/agents/api/hooks/{token}"), ref(AG+"routines.rs", r"schedule, a webhook or a core event")],
    "not run here: a routine run is an agentd session in the agent's workspace, which needs Incus.")
row("evolve","partial","AgentVerse skill proposals + AURORA Evolve service","POST /agents/api/skills/{name}/accept",[ag("/agents/api/skills/{name}/accept"), ref(AG+"skills.rs", r"pub async fn accept\(")],
    "Corrects E0003 (missing): agents propose skills and the owner accepts them. Missing: repeat detection, locked tests, admin approval by role. "+NB+".")
row("ledger","partial","AgentVerse usage ledger + AURORA Work Ledger","POST /api/usage/record; GET /api/usage/export.csv",[api("/usage/record"), api("/usage/export.csv"), ref(BZ+"buzz-audit/src/action.rs", r"pub enum AuditAction")],
    "Missing: the job-step ledger. Buzz audit takes a closed set of 17 actions with no write route, so AURORA writes its own signed chain.")
row("budgets","partial","AgentVerse budgets + AURORA Budget service","GET and PUT /api/agents/budgets, state",[api("/agents/budgets"), api("/agents/budgets/state"), ref(C+"budgets.rs", r'action != "warn"')],
    "Daily limit per workspace and total with warn or stop. Missing: per job, per agent, per desktop.")
row("autonomy","missing","AURORA autonomy service","Answers session permission requests according to trust level; reads agent policy",[PERM(), api("/agents/policy")],
    "No trust levels in AgentVerse.")
row("safety","partial","Freefall SafetyGate + AURORA safety gate","SafetyGate.check; NOCA approval_required; AgentVerse session permission; Hover questions ported to a local model",
    [RUNP, ref(FF+"safety/gate.py", r"^class SafetyGate"), ref(FF+"safety/gate.py", r"async def check\(self, cmd"), PERM(), ref("hover/src-rust/src/decision.rs", r"const MODEL: &str")],
    "Missing: one gate on every effect. Hover keyword rules held only 9 of 32 effect strings (9 of 23 English, 0 of 9 other languages) and caught 2 of 6 injections (E0006), so classify by declared capability, not label. Hover's five questions go to gemini-decision-2, or offline to the main model (hover/docs/DECISION-2.md, not exercised).")
row("deskagent","covered","Freefall + Skyfall","One WebSocket per session (Freefall protocol)",[RUNP, ref("freefall/protocol/README.md", r"One WebSocket per session"), ref("skyfall/swift/Package.swift", r"macOS\(\.v27\)")],
    "Freefall brain tests ran here. Desktop apps not run here: need a desktop session, and Skyfall needs macOS 27 on Apple silicon. AURORA writes the server adapter.")
row("voice","partial","AgentVerse voice + local speech server + AURORA","POST /agents/api/voice/transcribe, speak",[ag("/agents/api/voice/transcribe"), ag("/agents/api/voice/speak"), ref(FF+"audio/local_speech.py", r"parakeet:v3")],
    "Missing: speech models on the server and hold-to-talk for the whole system.")
row("settings","missing","AURORA settings service","Writes through /api/settings/desktop, /agents/api/settings, /api/apps/{name}/settings",[api("/settings/desktop"), ag("/agents/api/settings"), api("/apps/{name}/settings")],
    "No scopes, locks, search, history, or undo anywhere.")
row("setup","partial","AgentVerse wizard + AURORA wizard","/api/setup, tailscale login, edge-host, done",[api("/setup"), api("/setup/tailscale/login"), api("/setup/done")],
    "Missing: company and just-me paths. "+NB+".")
row("admincenter","missing","AURORA Admin center over Keycloak and Buzz","Keycloak Admin REST /admin/realms/{realm}/users and groups (documentation); Buzz kinds 9000 and 9001; role proxy upstreams",
    [ref(BZ+"buzz-core/src/kind.rs", r"KIND_NIP29_PUT_USER: u32"), ref(BZ+"buzz-core/src/kind.rs", r"KIND_NIP29_REMOVE_USER: u32")]+PROXY(),
    "Buzz admin-web and the Keycloak console are separate, partial tools. AgentVerse has no user accounts.")
row("identity","partial","Keycloak + AURORA sign-in and role proxy","OIDC to Keycloak; proxy set as the edge upstreams",PROXY()+[ref(API, r"API has no authorization"), ref(A+"store/keycloak-coolify/manifest.yaml", r"^name: ")],
    "cloudd and agents APIs have no authorization (E0005), so AURORA authorizes in front, default deny. Passkeys, Entra ID, AD, SCIM rest on Keycloak documentation only (not cloned). Missing: the proxy; app, preview, and Coder routes are not covered by it.")
row("compliance","partial","Buzz audit + AURORA compliance service","Buzz /query for export; /api/usage/export.csv",[QUERY(), api("/usage/export.csv"), ref(BZ+"buzz-audit/src/lib.rs", r"Tamper-evident")],
    "Audit hash chain only. Missing: retention, legal holds, eDiscovery, consent, export.")
row("orgchart","missing","AURORA org chart over the Keycloak Admin API","Keycloak Admin REST /admin/realms/{realm}/groups and users (documentation)",["bench/r002/wf2fd/out/keycloak_rest.txt"],
    "Keycloak is not cloned; the paths come from its published REST reference. No chart is drawn by any component.")
row("integrations","missing","AURORA Teams, Zoom, and Webex connectors","Connector as MCP server; vendor APIs (not in any clone)",[MCP()],
    "No connector in any base component. Vendor clouds cannot be tested here.")
row("passwords","partial","AgentVerse vault + gate + AURORA","Gate header insertion; app setting reveal and rotate",[RUNG, ref(C+"gate.rs", r"header_up Authorization"), api("/apps/{name}/settings/{key}/reveal"), api("/apps/{name}/settings/{key}/rotate")],
    "Gate key insertion rendered here. Missing: the same for every app credential; the reveal route returns app passwords and has no authorization without the proxy.")
row("updates","covered","AgentVerse updates","/api/updates/apply, rollback",[api("/updates/rollback"), ref(C+"updates.rs", r"fn rollback_update")],
    "not run here: needs systemd units on a server install.")
row("backups","covered","AgentVerse backups","/api/backups, snapshot, run",[api("/backups/snapshot"), ref(C+"backup.rs", r'"snapshot", "-r"')],
    "not run here: needs a ZFS pool; zfs is not installed. No remote repository or whole-system restore yet.")
row("channels","partial","AgentVerse channels","GET and POST /agents/api/notify/channels, test",[ag("/agents/api/notify/channels"), ag("/agents/api/notify/channels/{id}/test")],
    "Missing: a run here. Nothing in it needs a container, KVM, or a GPU, so the label covered (not run here) of E0003 does not hold. "+NB+".")
row("devices","partial","AgentVerse PWA + Tauri","Push subscribe; Tauri invoke_handler",[ag("/agents/api/push/subscribe"), ref("tauri/crates/tauri/src/lib.rs", r"invoke_handler\(tauri::generate_handler")],
    "Missing: Tauri shell, phone app packaging, and a device list.")
row("network","partial","Tailscale (in AgentVerse) + Headscale","Installer and /api/setup/tailscale/login",[ref(A+"bootstrap/host/install-host.sh", r"install_tailscale\(\)"), api("/setup/tailscale/login")],
    "Missing: Headscale (BSD-3-Clause, not cloned) and the air-gapped login server setting.")
row("airgap","partial","AgentVerse updates + AURORA air-gap service","POST /api/updates/upload",[api("/updates/upload")],
    "Offline package upload with a checksum. Missing: signatures, offline app images and models.")
row("workspace","missing","AURORA workspace service","Own store, served behind the same proxy upstreams",PROXY(),
    "In AgentVerse 'workspace' means a project container, not the company.")
row("desktops","missing","AURORA desktops service over AgentVerse projects","/api/projects, /api/agents/layout",[api("/projects"), api("/agents/layout")],
    "No grouping of projects, apps, agents, and windows.")
row("personal","partial","AgentVerse single user + AURORA","Proxy upstreams with one Owner",PROXY()+[ref(A+"README.md", r"no user accounts")],
    "Single-user use works as the owner. Missing: an Owner account and role.")
row("widgets","partial","AgentVerse desktop","GET /api/widgets/feed",[ref(A+"desktop/src/lib/widgets.svelte.ts", r"^export type WidgetType"), api("/widgets/feed")],
    "Missing: a run here and the AURORA look. Desktop node modules are not installed.")
row("scapes","missing","AURORA interface","Own theme; stored through /api/settings/desktop",[api("/settings/desktop")],"The 11 Scapes and the Signature theme do not exist.")
row("events","missing","AURORA interface","Subscribes to GET /api/events",[EVENTS()],"The desktop plays no sounds.")
row("fidelity","missing","AURORA interface (own Svelte app on Tauri)","Own client over cloudd and agents HTTP APIs",[api("/openapi.json"), ag("/agents/api/core/{*path}")],
    "Restyling the AgentVerse desktop in place would fork it; a separate client over the APIs does not. That client is large work.")
row("languages","partial","AgentVerse i18n + AURORA","Dictionary definitions in the desktop",[ref(A+"desktop/src/lib/i18n/define.ts", r"^export type Lang ")],
    "English, Russian, Ukrainian, Spanish. Missing: Arabic and right to left layout.")
row("operability","missing","AURORA kernel (operability and Ask)","Drives apps via MCP, NOCA workers, and the HTTP APIs behind the proxy",[MCP(), api("/openapi.json")]+PROXY(),
    "AgentVerse states it is not voice controlled.")
row("search","partial","Buzz search + AgentVerse session search + AURORA","buzz-search; GET project search and /agents/api/search",[ref(BZ+"buzz-search/src/lib.rs", r"pub async fn search\("), api("/projects/{name}/search"), ag("/agents/api/search")],
    "Messages and agent sessions. Missing: one index over meetings, files, artifacts, people, and jobs with clearance filtering.")
row("models","partial","AgentVerse LLM gate + local model apps + AURORA model policy","/api/llm/routes, chat",[api("/llm/routes"), api("/llm/routes/{id}/chat"), ref(A+"store/ollama-cpu/manifest.yaml", r"^name: ")],
    "Missing: classification rule, cloud labelling, per-desktop policy, NIM. Large local models need a GPU.")

ids = [f["id"] for f in F]
assert sorted(ids) == sorted(R) and len(ids) == 55
n = {s: sum(R[i][0] == s for i in ids) for s in ("covered", "partial", "missing")}
esc = lambda s: s.replace("|", "\\|")
M = [f"""# MASTER: AURORA G1 INVENTORY (first master, round 2)

Result: {n['covered']} covered, {n['partial']} partial, {n['missing']} missing, of 55. No feature has been shown impossible by any route; no kill criterion is met (AgentVerse is Apache-2.0; KVM hosting itself was not testable here).

Status rule used: covered = the capability was run here, or it cannot run here for a hardware, daemon, or OS reason and the source shows it. Code that could run but was not built is partial, and the row says so.
Changes from E0003 (14 covered, 24 partial, 17 missing): channels covered to partial; decide and evolve missing to partial (AgentVerse has the pieces, section 7). Stronger evidence for gate (renderer run here) and workers (approval pause run here).

Paths: clone paths are relative to the bench clones ({B}); paths starting bench/ are relative to the run folder; out/ is beside this file. Every line number is resolved by regex in make_master.py; the cited text is in bench/r002/wf2fd/out/refs.txt.

## 1. Gap matrix (L1, L4)

| id | status | component or AURORA service | interface used | evidence | note |
|---|---|---|---|---|---|"""]
for i in ids:
    st, comp, how, refs, note = R[i]
    if st == "covered": refs = refs + ["out/refs.txt"]   # gapfind needs one plain file path (E0001)
    M.append(f"| {i} | {st} | {esc(comp)} | {esc(how)} | {'; '.join(dict.fromkeys(refs))} | {esc(note)} |")
M.append(open(os.path.join(W, "sections.md")).read())
open(os.path.join(W, "MASTER.md"), "w").write("\n".join(M))
os.makedirs(os.path.join(W, "out"), exist_ok=True)
open(os.path.join(W, "out/refs.txt"), "w").write("".join(f"{k}\t{v}\n" for k, v in sorted(seen.items())))
print(n, "clone refs:", len(seen))
