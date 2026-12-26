#!/usr/bin/env python3
"""Proof per covered row: the route is declared WITH its handler, and every handler or callee BODY holds the acting line
(comments and test modules removed). Usage: proofs.py [clone_root]. Exit 1 if any covered row fails.
It cannot see: dead branches, whether the code runs, who may call it, or whether the feature text is fully met."""
import os, re, sys, glob
B = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/810509977660/bench"
A = "AgentVerse-OS/"; C = A+"cloudd/src/"; G = A+"agents/src/"; D = A+"agentd/src/"
def code(path):
    """lines with comments blanked; stops at the test module"""
    out, block = [], False
    for l in open(os.path.join(B, path), errors="ignore").read().split("\n"):
        if re.match(r"\s*(#\[cfg\(test\)\]|mod tests\b)", l): break
        if block:
            if "*/" in l: block, l = False, l.split("*/", 1)[1]
            else: l = ""
        if re.match(r"\s*/\*", l) and "*/" not in l: block, l = True, ""
        out.append("" if re.match(r"\s*(//|#)(?!\[)", l) else l)
    return out
def body(path, head):
    L = code(path)
    for i, l in enumerate(L):
        if re.search(head, l):
            depth, started = 0, False
            for j in range(i, len(L)):
                s = re.sub(r'"(\\.|[^"\\])*"|//.*', '""', L[j]); depth += s.count("{")-s.count("}"); started |= "{" in s
                if started and depth <= 0: return [(k+1, L[k]) for k in range(i, j+1)]
    return []
def fn(path, name): return ("body", path, r"\bfn %s\s*[(<]" % name)
def step(kind, path, head, rx):
    if kind == "line": lines = list(enumerate(code(path), 1))
    else: lines = body(path, head)
    for n, l in lines:
        if re.search(rx, l): return f"{path}:{n}: {l.strip()[:110]}"
    return None
def rt(path, route, handler): return ("line", path, "", r'\.route\("%s", .*\b%s\b' % (re.escape(route), handler))
def b(path, name, rx): return ("body", path, r"\bfn %s\s*[(<]" % name, rx)
def go(path, head, rx): return ("body", path, head, rx)
P = {
 "projects": [rt(C+"api.rs","/projects/{name}/workspace/start","workspace_start"), b(C+"api.rs","workspace_start","workspace_transition"),
   b(C+"service.rs","workspace_transition",r"self\.coder\.build"), go(A+"templates/incus/main.tf",r'^resource "incus_instance" "workspace"',r"image\s*=|type\s*=")],
 "files": [rt(C+"api.rs","/files/{root}/list","files_list"), b(C+"api.rs","files_list",r"file_list"), b(C+"files.rs","file_roots",r"list_projects"),
   b(C+"files.rs","file_list",r"read_dir"), b(C+"files.rs","file_list",r"incus\.exec"), rt(C+"api.rs","/files/{root}/upload","files_upload"), b(C+"files.rs","file_write",r"fs::write|incus\.")],
 "terminal": [rt(C+"api.rs","/projects/{name}/ptys/{id}/ws","pty_ws"), b(C+"api.rs","pty_ws",r"agentd_ws"), b(C+"api.rs","agentd_ws",r"pty_relay"),
   rt(D+"main.rs","/v1/ptys","pty_create"), b(D+"main.rs","pty_create",r"PtySession::spawn"), b(D+"pty.rs","spawn",r"openpty"), b(D+"pty.rs","spawn",r"spawn_command")],
 "vscode": [go(A+"templates/incus/main.tf",r'^module "code-server"',r'source\s*=\s*"registry\.coder\.com/coder/code-server'), go(A+"templates/incus/main.tf",r'^module "code-server"',r"agent_id\s*=")],
 "mcp": [rt(C+"api.rs","/projects/{name}/mcp","project_mcp_set"), b(C+"api.rs","project_mcp_set",r'post_slow\("/v1/mcp"'), rt(D+"main.rs","/v1/mcp","mcp_set"),
   b(D+"main.rs","mcp_set",r"mcp::save"), b(D+"mcp.rs","save",r"fs::write"), b(D+"mcp.rs","save",r"script_for"), rt(G+"main.rs","/agents/api/skills","skills::create"), b(G+"skills.rs","create",r"save\(&app")],
 "store": [rt(C+"api.rs","/apps/{name}/install","install_app"), b(C+"api.rs","install_app",r"app_install"), b(C+"service.rs","app_install",r"komodo\.deploy"),
   b(C+"appdata.rs","app_repair",r"redeploy"), b(C+"service.rs","app_link",r"redeploy"), b(C+"backup.rs","app_restore",r'run\("rsync"')],
 "gate": [rt(C+"api.rs","/projects/{name}/grants","grant"), b(C+"api.rs","grant",r"s\.grant"), b(C+"service.rs","grant",r"^\s+self\.render_gate\(&st\)\.await\?;"),
   b(C+"service.rs","render_gate",r"gate::render_caddyfile"), b(C+"gate.rs","render_caddyfile",r"no grant")],
 "workers": [go("NOCA/internal/openshell/runtime.go",r"func \(r \*Runtime\) createSandboxUntilReady\b",r'"sandbox", "create"'),
   go("NOCA/internal/openshell/runtime.go",r"func \(r \*Runtime\) CreateSandboxOwnedAtGatewayWithEnv\b",r"exec\.CommandContext"),
   ("line","NOCA/agent/src/noca_agent/orchestrator.py","",r"approval_required=.*needs_approval\("),
   ("line","NOCA/internal/vmdashboard/server.go","",r'HandleFunc\("/api/vms", s\.handleVMs\)'), ("line","NOCA/internal/vmdashboard/server.go","",r's\.mux\.Handle\("/ws/vm", s\.proxy')],
 "flows": [rt(G+"main.rs","/agents/api/routines/{id}/run","routine_run"), b(G+"routines.rs","routine_run",r"launch\("), b(G+"routines.rs","launch_full",r'core_post\(&format!\("/projects/\{\}/sessions"'),
   rt(G+"main.rs","/agents/api/hooks/{token}","routines::hook"), b(G+"routines.rs","hook",r"launch"), ("line",G+"routines.rs","",r"due_schedules\(routines, tz"), ("line",G+"routines.rs","",r'trigger\.kind == "event"')],
 "updates": [rt(C+"api.rs","/updates/apply","updates_apply"), b(C+"api.rs","updates_apply",r"apply_update"), b(C+"updates.rs","apply_update",r"fs::rename\(&tmp, &bin\)"),
   rt(C+"api.rs","/updates/rollback","updates_rollback"), b(C+"updates.rs","rollback_update",r"fs::rename\(&tmp, &bin\)")],
 "backups": [rt(C+"api.rs","/backups/run","backups_run"), b(C+"api.rs","backups_run",r"backup_cycle"), b(C+"backup.rs","backup_cycle",r"snapshot_of\("),
   b(C+"backup.rs","backup_cycle",r"restic_backup\("), b(C+"backup.rs","snapshot_of",r"zfs")],
}
bad = 0
for row, steps in P.items():
    got = []
    for s in steps:
        try: got.append(step(*s))
        except FileNotFoundError: got.append(None)
    ok = all(got); bad += not ok
    print(f"{'PASS' if ok else 'FAIL'} {row}: {sum(map(bool,got))}/{len(steps)} lines")
    for s, g in zip(steps, got): print("    " + (g or f"MISSING {s[1]} {s[3]}"))
    if row == "store":
        n = len(glob.glob(os.path.join(B, A, "store/*/manifest.yaml"))); print(f"    store manifests counted: {n}")
print(f"covered rows: {len(P)}, failed: {bad}")
sys.exit(1 if bad else 0)
