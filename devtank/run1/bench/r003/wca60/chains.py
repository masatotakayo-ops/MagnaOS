"""For each covered row: route registered -> handler body -> the function that does the work (body) -> effect tokens.
A link holds only if the body is found and contains the named call. Prints held/total per row. Static, nothing runs."""
from rs import *
C, D, G = AV/'cloudd/src', AV/'agentd/src', AV/'agents/src'
# row: [(route regex, router file, handler file, handler, call in handler, worker file, worker fn, effect regex)]
def cl(route, h, call, wf, w, eff): return (route, C/'api.rs', C/'api.rs', h, call, wf, w, eff)
T = {
 'projects': [cl(r'"/projects", get\(list_projects\)\.post\(apply_project\)', 'apply_project', 'project_apply', C/'service.rs', 'project_apply', r'coder\.|incus\.|komodo\.'),
              cl(r'/workspace/start"', 'workspace_start', 'workspace_transition', C/'service.rs', 'workspace_transition', r'coder\.')],
 'files': [cl(r'/files/\{root\}/list"', 'files_list', 'file_list', C/'files.rs', 'file_list', r'read_dir'),
           cl(r'/files/\{root\}/upload"', 'files_upload', 'file_write', C/'files.rs', 'file_write', r'file_push'),
           cl(r'/projects/\{name\}/fs/file"', 'fs_write', '/v1/fs/file', D/'fs.rs', 'write', r'fs::')],
 'terminal': [cl(r'/ptys", get\(pty_list\)\.post\(pty_create\)', 'pty_create', 'pty_create', D/'pty.rs', 'spawn', r'spawn_command'),
              cl(r'/ptys/\{id\}/ws"', 'pty_ws', 'agentd_ws', D/'main.rs', 'pty_attach', r'ws|upgrade')],
 'mcp': [cl(r'/mcp", get\(project_mcp\)\.post\(project_mcp_set\)', 'project_mcp_set', '/v1/mcp', D/'mcp.rs', 'save', r'script_for'),
         (r'"/agents/api/skills", get\(skills::list\)\.post\(skills::create\)', G/'main.rs', G/'skills.rs', 'create', '', G/'skills.rs', 'create', r'write|push|insert|save')],
 'flows': [(r'"/agents/api/routines/\{id\}/run"', G/'main.rs', G/'routines.rs', 'routine_run', 'launch', G/'routines.rs', 'launch_full', r'agentd|session|spawn'),
           (r'"/agents/api/hooks/\{token\}"', G/'main.rs', G/'routines.rs', 'hook', 'launch', G/'routines.rs', 'start', r'"event"')],
 'updates': [cl(r'/updates/apply"', 'updates_apply', 'apply_update', C/'updates.rs', 'apply_update', r'rename'),
             cl(r'/updates/rollback"', 'updates_rollback', 'rollback_update', C/'updates.rs', 'rollback_update', r'\.prev')],
 'backups': [cl(r'/backups/snapshot"', 'backups_snapshot', 'backup_cycle', C/'backup.rs', 'snapshot_of', r'"snapshot"'),
             cl(r'/backups/run"', 'backups_run', 'backup_cycle', C/'backup.rs', 'restic_backup', r'"backup"'),
             cl(r'/apps/\{name\}/restore/\{snap\}"', 'app_restore', 'app_restore', C/'backup.rs', 'app_restore', r'fs|copy|rename|run')],
}
for row, chains in T.items():
    ok = 0; out = []
    for route, rf, hf, h, call, wf, w, eff in chains:
        r = grepn(rf, route); hb = fn(hf, h); wb = fn(wf, w)
        good = bool(r and hb and call in hb[1] and wb and re.search(eff, wb[1]))
        ok += good
        out.append('   %s route %s:%s handler %s:%s(%s) worker %s:%s(%d lines)' % ('OK  ' if good else 'FAIL', rf.relative_to(AV), r[:1], h, hb and hb[0], call, wf.relative_to(AV), wb and wb[0], wb[1].count('\n')+1 if wb else 0))
    print('%-9s chains held %d/%d' % (row, ok, len(chains))); print('\n'.join(out))
# vscode: what of the capability is in the clone at all
tf = AV/'templates/incus/main.tf'
m = item(tf, r'^module "code-server"')
print('vscode    module at templates/incus/main.tf:%d source=%s version=%s' % (m[0], re.search(r'source\s*=\s*"([^"]+)"', m[1]).group(1), re.search(r'version\s*=\s*"([^"]+)"', m[1]).group(1)))
print('          module source files in clone:', len([p for p in AV.rglob('*') if 'modules' in p.parts and 'code-server' in p.parts]))
print('          "Without internet from the workspace the install fails" at main.tf:', grepn(tf, r'Without internet from the workspace'))
for f in sorted((AV/'store/code-server').glob('*.yaml')):
    print('          store app file', f.relative_to(AV), [l.strip() for l in src(f).splitlines() if re.search(r'image:', l)])
