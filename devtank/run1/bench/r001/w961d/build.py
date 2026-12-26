"""Build the gap matrix. Every probe is re-run against the shared clones; output goes to ev/<id>.txt.
Probe: (path under the bench, regex). Absence probe: ("!path", regex) must give 0 hits."""
import json, os, re, sys, functools

HERE = os.path.dirname(os.path.abspath(__file__))
B = "/tmp/claude-0/s/810509977660/bench"
FEATURES = os.path.join(HERE, "../../spec/features.json")
SKIP = {".git", "node_modules", "target", "dist"}

@functools.lru_cache(None)
def files(root):
    p = os.path.join(B, root)
    if os.path.isfile(p): return [p]
    out = []
    for d, ds, fs in os.walk(p):
        ds[:] = sorted(x for x in ds if x not in SKIP)
        out += [os.path.join(d, f) for f in sorted(fs)]
    return out

def grep(root, rx, limit):
    c, hits = re.compile(rx, re.I), []
    for f in files(root):
        try:
            if os.path.getsize(f) > 1_500_000: continue
            with open(f, encoding="utf-8") as h:
                for n, line in enumerate(h, 1):
                    if c.search(line):
                        hits.append((os.path.relpath(f, B), n, line.strip()[:160]))
                        if len(hits) >= limit: return hits
        except (UnicodeDecodeError, OSError): pass
    return hits

A, C = "AgentVerse-OS/", "AgentVerse-OS/cloudd/src/"
AG, BZ = "AgentVerse-OS/agents/src/", "buzz/crates/"
NRH_AV = "not run here: cloudd needs a Docker daemon and Incus on a server install; neither is on this machine"
BZ_NR = "source only, not run: build needs Rust crates that cells may not download"
RAN = "run here: ev/pytest.txt"

# id: (status, provider, probes, note)
R = {
"ask": ("partial", "AgentVerse agents service + AURORA Ask service", [(C+"api.rs", r"sessions/\{id\}/prompt"), (AG+"simplechat.rs", r"^//!")], "Has per-project sessions and a plain model chat. Missing: one Ask conversation across the workspace with evidence and actions."),
"inbox": ("missing", "AURORA Inbox service + mail and chat connectors", [("!"+A+"cloudd", r"graph\.microsoft|gmail\.googleapis|zoom\.us|webex"), ("!"+BZ, r"graph\.microsoft|gmail\.googleapis|zoom\.us|webex")], "No connector in AgentVerse core or Buzz. Buzz messages would be one source."),
"decide": ("missing", "AURORA Decide service", [(C+"api.rs", r"sessions/\{id\}/permission"), ("NOCA/agent/README.md", r"respond.*--decision approve")], "Only per-engine prompts exist (AgentVerse, NOCA). No single queue with evidence and undo."),
"artifacts": ("missing", "AURORA Artifacts service + adopted editors", [(A+"store/filestash/compose.yaml", r"image: onlyoffice/documentserver"), (A+"store/drawio/manifest.yaml", r"name|id")], "Store has drawio, hedgedoc, etherpad, nextcloud, and an OnlyOffice server bundled inside filestash (OnlyOffice is AGPL by its own documentation, not checked here). No versioned artifact model."),
"people": ("partial", "Buzz", [(BZ+"buzz-core/src/kind.rs", r"KIND_PROFILE\b|KIND_DM_OPEN|KIND_PRESENCE_UPDATE")], BZ_NR+". Missing: AURORA client screen."),
"agents": ("partial", "Buzz + AgentVerse engines + AURORA bridge", [("buzz/README.md", r"humans and AI agents"), ("buzz/crates/buzz-persona", r"struct .*Persona")], BZ_NR+". Missing: bridge from Buzz agent identity to agentd engines, categories."),
"groups": ("partial", "Buzz", [(BZ+"buzz-core/src/kind.rs", r"KIND_CANVAS|KIND_STREAM_MESSAGE\b|KIND_FORUM")], BZ_NR+". Missing: AURORA client screen."),
"meetings": ("partial", "LiveKit server + LiveKit agents + AURORA meeting service", [("livekit/pkg/service/roomservice.go", r"func \(s \*RoomService\) CreateRoom"), ("livekit/pkg/service/roommanager.go", r"StartEgress"), ("agents/livekit-agents/livekit/agents/voice/agent_session.py", r"^class AgentSession\b")], "source only, not run: Go modules and Python package not downloaded. Missing: scheduling, notes, consent notice; recording needs the separate Egress service (not cloned)."),
"calendar": ("missing", "AURORA Calendar service + Outlook and Google connectors", [("!"+A+"cloudd", r"calendar\.events|googleapis\.com/calendar|caldav"), ("!"+BZ, r"googleapis\.com/calendar|caldav")], "Store has a CalDAV server app only; no sync or find-a-time."),
"activity": ("partial", "AgentVerse events + AURORA Activity view", [(C+"api.rs", r'path = "/api/events"'), (AG+"routines.rs", r"runs. table")], "source only. Has core event feed and routine runs. Missing: one view of now, live, scheduled, done, improved."),
"projects": ("covered", "AgentVerse cloudd + Incus", [(C+"api.rs", r'"/projects/\{name\}/workspace/start"'), (A+"templates/incus/main.tf", r"security\.nesting")], NRH_AV),
"files": ("covered", "AgentVerse", [(C+"api.rs", r'"/files/\{root\}/(list|upload)"'), (C+"api.rs", r'"/projects/\{name\}/fs"')], NRH_AV),
"terminal": ("covered", "AgentVerse agentd", [(A+"agentd/src/pty.rs", r"openpty|PtySize"), (C+"api.rs", r"ptys/\{id\}/ws")], NRH_AV),
"vscode": ("covered", "AgentVerse workspace template (code-server)", [(A+"templates/incus/main.tf", r'module "code-server"')], NRH_AV),
"engines": ("partial", "AgentVerse agentd + AURORA engine", [(A+"agentd/src/engines.rs", r'Engine \{ id: "')], "Six engines in source (needs Incus to run). Missing: the company's own model as a seventh engine and the AURORA engine."),
"mcp": ("covered", "AgentVerse agentd + agents skills", [(A+"agentd/src/mcp.rs", r"mcp\.json"), (AG+"skills.rs", r"Service skills catalog")], NRH_AV),
"store": ("covered", "AgentVerse store", [(C+"api.rs", r'"/apps/\{name\}/(install|repair|snapshots|links)"')], "978 manifests counted here (ev/store_count.txt); install, links, snapshots, repair "+NRH_AV),
"gate": ("covered", "AgentVerse cloudd gate", [(C+"gate.rs", r"no grant"), (C+"api.rs", r'"/projects/\{name\}/grants"')], NRH_AV),
"opcap": ("missing", "AURORA operability service", [("!"+A+"cloudd/src", r"capability.?card|coverage.?score|fully.?operable")], "Nothing maps or scores app functions."),
"workers": ("covered", "NOCA + OpenShell", [("NOCA/agent/README.md", r"paused, inspected and resumed|pauses for your approval"), ("NOCA/README.md", r"OpenShell\).*sandbox"), ("OpenShell/README.md", r"Kernel-level enforcement")], "not run here: needs KVM for target desktops and a Docker daemon for the sandbox; /dev/kvm and the daemon are absent. Watch uses NOCA's VM dashboard."),
"wall": ("covered", "NOCA VM dashboard", [("NOCA/internal/vmdashboard/assets/index.html", r"grid-selector|novnc"), ("NOCA/internal/vmdashboard/server.go", r"^package vmdashboard")], "not run here: needs running target VMs (KVM). Shows VMs in a grid; AURORA restyles it."),
"teach": ("partial", "Freefall routines + NOCA replay + AURORA recorder", [("freefall/src/freefall/tasks/routines.py", r"Portable steps from an acknowledged task"), ("freefall/tests/test_routine_capture.py", r"Exercise routine replay")], RAN+" (capture and replay of an agent's task). Missing: recording a person's own demonstration and the sealed replay check in NOCA."),
"flows": ("covered", "AgentVerse routines", [(AG+"routines.rs", r"schedule, a webhook or a core event")], "not run here: the agents service runs beside cloudd (Docker and Incus absent)"),
"evolve": ("missing", "AURORA Evolve service", [("!"+A+"agents/src", r"held.?out|locked score|self.?improv")], "Agents can propose skills; no repeat detection, locked tests, or admin approval."),
"ledger": ("partial", "AgentVerse usage ledger + AURORA Work Ledger", [(C+"api.rs", r'"/usage/(record|export\.csv)"'), (BZ+"buzz-audit/src/action.rs", r"pub enum AuditAction"), (BZ+"buzz-relay/src/handlers/ingest.rs", r"restricted: unknown event kind"), ("!"+BZ+"buzz-relay/src/router.rs", r'\.route\("[^"]*audit[^"]*",\s*(post|put)')], "Spend ledger exists. Buzz audit log takes a closed set of actions and has no write route, so Work Ledger steps cannot be appended from outside: AURORA needs its own signed chain."),
"budgets": ("partial", "AgentVerse budgets + AURORA Budget service", [(C+"budgets.rs", r"`total` or a workspace name"), (C+"budgets.rs", r'action != "warn"')], "Daily limit per workspace and total with warn or stop. Missing: per job, per agent, per desktop."),
"autonomy": ("missing", "AURORA autonomy service", [("!"+A+"agents/src", r"autonomy|trust.?level")], "No trust levels anywhere in AgentVerse."),
"safety": ("partial", "Freefall SafetyGate (desktop) + AURORA safety gate", [("freefall/src/freefall/safety/gate.py", r"^class SafetyGate"), ("hover/src-rust/src/decision.rs", r'"is_destructive_or_external"|"prompt_injection_detected"|"prev_step_succeeded"'), ("hover/src-rust/src/decision.rs", r'const MODEL: &str = "gemini')], "Run here offline: Freefall gate (ev/gate_demo.txt). Hover's five questions go to a cloud model, so they need a local model port. Missing: one gate for every workspace effect."),
"deskagent": ("covered", "Freefall + Skyfall", [("freefall/protocol/README.md", r"One WebSocket per session"), ("skyfall/swift/Package.swift", r"macOS\(\.v27\)")], "Freefall brain tests run here (ev/pytest.txt); not run here: the desktop apps need a desktop session, and Skyfall needs macOS 27 on Apple silicon. AURORA still writes the server adapter."),
"voice": ("partial", "AgentVerse voice + local speech server + AURORA", [(AG+"voice.rs", r"OpenAI-compatible"), ("freefall/src/freefall/audio/local_speech.py", r"parakeet:v3")], "Dictate and read aloud through cloud or a compatible URL. Missing: speech models on the server and hold-to-talk for the whole system."),
"settings": ("missing", "AURORA settings service", [("!"+A+"desktop/src/lib/Settings.svelte", r"\bundo\b|\bhistory\b|\block(ed)?\b")], "AgentVerse has a Settings window without scopes, locks, history, or undo."),
"setup": ("partial", "AgentVerse wizard + AURORA wizard", [(C+"setup.rs", r"First-run wizard")], "source only. Has Tailscale, DNS, certificate, first project. Missing: company and just-me paths."),
"admincenter": ("missing", "AURORA Admin center (over Keycloak and Buzz admin APIs)", [(A+"README.md", r"no user accounts"), ("buzz/admin-web", r"<title>|moderation")], "Buzz admin-web and the Keycloak console are separate, partial tools."),
"identity": ("partial", "Keycloak + AURORA sign-in proxy", [(C+"api.rs", r"API has no authorization"), (A+"store/keycloak-coolify/manifest.yaml", r"keycloak")], "documentation only (ev/keycloak_docs.txt), not cloned or run: passkeys, LDAP and AD, brokering, SCIM. Missing: AgentVerse API has no sign-in, so AURORA must put an authenticating proxy in front."),
"compliance": ("partial", "Buzz audit + AURORA compliance service", [(BZ+"buzz-audit/src/lib.rs", r"Tamper-evident"), ("!"+BZ, r"legal.?hold|ediscovery")], "Audit hash chain only. Missing: retention, legal holds, eDiscovery, consent, export."),
"orgchart": ("missing", "AURORA org chart over the Keycloak Admin API", [("!"+A+"desktop/src", r"org.?chart")], "Keycloak stores users and groups but draws no chart (documentation)."),
"integrations": ("missing", "AURORA Teams, Zoom, and Webex connectors", [("!"+A+"cloudd", r"graph\.microsoft|zoom\.us|webexapis"), ("!"+BZ, r"graph\.microsoft|zoom\.us|webexapis")], "No connector in any base component. Cloud interfaces cannot be tested here."),
"passwords": ("partial", "AgentVerse vault + gate + AURORA", [(C+"gate.rs", r"header_up Authorization"), (C+"store.rs", r"age::x25519::Identity"), (A+"desktop/src/lib/Vault.svelte", r"Passwords and access")], "source only. The gate adds keys for external providers. Missing: that for every app credential; the vault screen reveals app passwords."),
"updates": ("covered", "AgentVerse updates", [(C+"updates.rs", r"rollback to `\.prev`")], "not run here: needs systemd units on a server install"),
"backups": ("covered", "AgentVerse backups", [(C+"backup.rs", r"ZFS snapshots and restic")], "not run here: needs a ZFS pool; zfs is not installed. No remote repository or whole-system restore yet."),
"channels": ("covered", "AgentVerse channels", [(AG+"channels.rs", r"Telegram, Slack, Discord")], "not run here: the agents service runs beside cloudd (Docker and Incus absent)"),
"devices": ("partial", "AgentVerse PWA + Tauri", [(A+"desktop/src/App.svelte", r"serviceWorker\.register"), ("tauri/README.md", r"Android\s*\|")], "source only. PWA exists. Missing: Tauri shell and phone app packaging."),
"network": ("partial", "Tailscale (in AgentVerse) + Headscale", [(C+"setup.rs", r"tailscale status --json"), ("!"+A+"cloudd/src", r"headscale|login.server")], "Tailscale setup exists. Missing: Headscale (not cloned) and the air-gapped login server setting."),
"airgap": ("partial", "AgentVerse updates + AURORA air-gap service", [(C+"api.rs", r'"/updates/upload"'), (C+"updates.rs", r"sha256 check"), ("!"+C+"updates.rs", r"signature|minisign|ed25519|cosign")], "Offline package upload with a checksum. Missing: signatures, offline app images and models."),
"workspace": ("missing", "AURORA workspace service", [("!"+A+"cloudd/src", r"company.?name|workspace.?display.?name")], "AgentVerse 'workspace' means a project container, not the company."),
"desktops": ("missing", "AURORA desktops service over AgentVerse projects", [("!"+A+"desktop/src/lib/windows.svelte.ts", r"virtual.?desktop|desktopId")], "One desktop only; no grouping of projects, apps, agents, windows."),
"personal": ("partial", "AgentVerse single user + AURORA", [(A+"README.md", r"personal server for one person")], "source only. Single-user use works as the owner. Missing: an Owner account and role."),
"widgets": ("partial", "AgentVerse desktop", [(A+"desktop/src/lib/widgets.svelte.ts", r"export type WidgetType")], "source only, not run: the desktop's node modules are not installed. Nine widget types; missing only the run and the AURORA look."),
"scapes": ("missing", "AURORA interface", [("!"+A+"desktop/src", r"HUMAIN|\bscapes?\b")], "AgentVerse has its own themes and wallpapers; the 11 Scapes and Signature theme do not exist."),
"events": ("missing", "AURORA interface", [("!"+A+"desktop/src", r"AudioContext|new Audio\(")], "The desktop plays no sounds."),
"fidelity": ("missing", "AURORA interface (restyled Svelte on Tauri)", [("!"+A+"desktop", r"Design Master")], "AgentVerse's look differs from the mockup; restyling edits the adopted desktop, which is a fork of its interface."),
"languages": ("partial", "AgentVerse i18n + AURORA", [(A+"desktop/src/lib/i18n/define.ts", r"LANGS"), ("!"+A+"desktop/src", r"dir=.rtl|arabic")], "source only. English, Russian, Ukrainian, Spanish. Missing: Arabic and right to left layout."),
"operability": ("missing", "AURORA kernel (operability and Ask)", [(A+"README.md", r"system itself is not voice-controlled")], "AgentVerse states the system is not voice controlled."),
"search": ("partial", "Buzz search + AgentVerse session search + AURORA", [(BZ+"buzz-search/src/lib.rs", r"pub async fn search"), (C+"api.rs", r'"/projects/\{name\}/search"')], "source only. Messages and agent sessions. Missing: one index over meetings, files, artifacts, people, jobs with clearance filtering."),
"models": ("partial", "AgentVerse LLM gate + local model apps + AURORA model policy", [(C+"api.rs", r'"/llm/routes"'), (A+"store/ollama-cpu/manifest.yaml", r"ollama")], "source only. Gate routes and local model apps. Missing: classification rule, cloud labelling, per-desktop policy, NIM."),
}

os.makedirs(os.path.join(HERE, "ev"), exist_ok=True)
feats = json.load(open(FEATURES))
assert sorted(R) == sorted(f["id"] for f in feats), "row set differs from features.json"
bad, rows = [], []
for f in feats:
    st, who, probes, note = R[f["id"]]
    out, src = [], []
    for root, rx in probes:
        if root.startswith("!"):
            root = root[1:]
            assert files(root), f"{f['id']}: no files under {root}"
            h = grep(root, rx, 5)
            out.append(f"ABSENCE grep -rniE '{rx}' {root} -> {len(h)} hits in {len(files(root))} files")
            out += [f"  {p}:{n}: {l}" for p, n, l in h]
            if h: bad.append((f["id"], "absence has hits", root, rx))
        else:
            h = grep(root, rx, 6 if "engines" in root else 3)
            out.append(f"FIND grep -rniE '{rx}' {root} -> {len(h)} shown")
            out += [f"  {p}:{n}: {l}" for p, n, l in h]
            if h: src.append(f"{h[0][0]}:{h[0][1]}")
            else: bad.append((f["id"], "no match", root, rx))
    open(os.path.join(HERE, "ev", f["id"] + ".txt"), "w").write("\n".join(out) + "\n")
    nrh = "not run here" if "not run here" in note else ""
    rows.append(f"| {f['id']} | {st} | {who} | ev/{f['id']}.txt | {', '.join(src) or 'absence only'} | {note} |")
open(os.path.join(HERE, "matrix.md"), "w").write(
    "# AURORA gap matrix (G1)\n\n| id | status | component or AURORA service | evidence | source | note |\n|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
for b in bad: print("PROBE PROBLEM", b)
print("rows", len(rows), "probe problems", len(bad))
