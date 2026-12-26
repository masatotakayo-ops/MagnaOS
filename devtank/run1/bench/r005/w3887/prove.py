#!/usr/bin/env python3
"""prove.py [row ...] | --selftest
For each covered row: a chain of source links in the bench clones, route -> handler -> service -> effect.
A link is (file, opening-line regex, regexes that must appear inside that block). Proves the source does it;
it does not execute it. Prints path:line per link and 'PROVEN row n/n'; exit 1 if any link fails.
Env B overrides the clone root."""
import os, re, shutil, sys, tempfile
import body as bm
from body import body
A='AgentVerse-OS/'; C=A+'cloudd/src/'; G=A+'agentd/src/'; S=A+'agents/src/'
def rt(path, handler, f=C+'api.rs'):   # route line that binds this exact handler
    return (f, r'\.route\("'+re.escape(path)+r'",.*\b'+handler+r'\b', [])
def fn(f, name, *must): return (f, r'\bfn '+name+r'\b', list(must))
ROWS={
 'projects':[rt('/projects/{name}/workspace/start','workspace_start'), fn(C+'api.rs','workspace_start',r'workspace_transition'),
   fn(C+'service.rs','workspace_transition',r'coder\.build'), (A+'templates/incus/main.tf',r'^resource "incus_instance" "workspace"',[r'"virtual-machine" : "container"'])],
 'files':[rt('/files/{root}/list','files_list'), fn(C+'api.rs','files_list',r'file_list'), fn(C+'files.rs','file_list',r'read_dir',r'incus\.exec'),
   rt('/files/{root}/upload','files_upload'), fn(C+'api.rs','files_upload',r'file_write'), fn(C+'files.rs','file_write',r'std::fs::write',r'incus\.file_push')],
 'terminal':[rt('/projects/{name}/ptys/{id}/ws','pty_ws'), fn(C+'api.rs','pty_ws',r'agentd_ws'), rt('/v1/ptys/{id}/ws','pty_attach',G+'main.rs'),
   fn(G+'main.rs','pty_attach',r'on_upgrade'), fn(G+'pty.rs','spawn',r'native_pty_system\(\)',r'spawn_command',r'take_writer')],
 'vscode':[(A+'templates/incus/main.tf',r'^module "code-server"',[r'coder/code-server/coder',r'agent_id = coder_agent'])],
 'mcp':[rt('/projects/{name}/mcp','project_mcp_set'), fn(C+'api.rs','project_mcp_set',r'/v1/mcp'), rt('/v1/mcp','mcp_set',G+'main.rs'),
   fn(G+'main.rs','mcp_set',r'mcp::save'), fn(G+'mcp.rs','save',r'std::fs::write'), rt('/agents/api/skills','skills::create',S+'main.rs'), fn(S+'skills.rs','create',r'save\(&app')],
 'store':[rt('/apps/{name}/install','install_app'), fn(C+'api.rs','install_app',r'app_install'), fn(C+'service.rs','app_install',r'komodo\.update_stack'),
   fn(C+'service.rs','app_link',r'put_link',r'redeploy'), fn(C+'appdata.rs','app_repair',r'chown_recursive',r'redeploy'), fn(C+'backup.rs','app_restore_points',r'list_snapshots')],
 'gate':[rt('/projects/{name}/grants','grant'), fn(C+'gate.rs','render_caddyfile',r'no grant',r'reverse_proxy')],
 'workers':[('NOCA/agent/src/noca_agent/executor.py',r'def needs_approval',[]),('NOCA/internal/openshell/runtime.go',r'CreateSandbox',[]),
   ('OpenShell/proto/openshell.proto',r'rpc ExecSandbox\(',[])],
 'wall':[('NOCA/internal/vmdashboard/server.go',r'HandleFunc\("/api/vms", s\.handleVMs\)',[]),
   ('NOCA/internal/vmdashboard/server.go',r'func \(s \*Server\) handleVMs',[r'store\.List\(\)',r'Encode\(out\)'])],
 'flows':[rt('/agents/api/routines/{id}/run','routines::routine_run',S+'main.rs'), fn(S+'routines.rs','routine_run',r'launch\('),
   rt('/agents/api/hooks/{token}','routines::hook',S+'main.rs'), fn(S+'routines.rs','hook',r'r\.token == token',r'webhook'),
   fn(S+'routines.rs','launch_full',r'/projects/\{\}/agentd'), (S+'routines.rs',r'^pub fn start\(',[r'schedule_tick',r'"event"'])],
 'deskagent':[('freefall/src/freefall/server/__init__.py',r'ws\.request\.path != "/v1/session"',[]),
   ('freefall/src/freefall/server/__init__.py',r'^async def serve\(',[r'listen\(hub\.websocket']),
   ('freefall/clients/protocol/src/lib.rs',r'SESSION_PATH: &str = "/v1/session"',[])],
 'updates':[rt('/updates/apply','updates_apply'), fn(C+'api.rs','updates_apply',r'apply_update'), fn(C+'updates.rs','apply_update',r'std::fs::copy\(&bin, &prev\)'),
   rt('/updates/rollback','updates_rollback'), fn(C+'updates.rs','rollback_update',r'std::fs::rename\(&tmp, &bin\)')],
 'backups':[rt('/backups/run','backups_run'), fn(C+'api.rs','backups_run',r'backup_cycle\("manual", true\)'), fn(C+'backup.rs','backup_cycle',r'snapshot_of'),
   fn(C+'backup.rs','snapshot_of',r'"zfs", &\["snapshot"')],
}
def link(f, sig, must):
    """line number if the link holds, else None. A link with no 'must' is a single-line assertion."""
    if not must:
        for i,l in enumerate(open(os.path.join(bm.B,f),errors='replace'),1):
            if re.search(sig,l) and not l.lstrip().startswith(('//','#')): return i
        return None
    r=body(f,sig)
    if not r: return None
    code='\n'.join(x for x in r[1].split('\n') if not x.lstrip().startswith(('//','#')))
    return r[0] if all(re.search(m,code) for m in must) else None
def prove(row, show=True):
    ok=0; refs=[]
    for f,sig,must in ROWS[row]:
        n=link(f,sig,must)
        if n: ok+=1; refs.append(f'{f}:{n}')
        if show: print(('OK  ' if n else 'FAIL'), row, f'{f}:{n}' if n else f+' '+sig)
    if show: print(('PROVEN' if ok==len(ROWS[row]) else 'UNPROVEN'), row, f'{ok}/{len(ROWS[row])}')
    return ok==len(ROWS[row]), refs
def selftest():
    """Break each link with a 'must' (block body removed) and each route (handler renamed); count catches."""
    real=bm.B; planted=caught=0
    for row,links in ROWS.items():
        for k,(f,sig,must) in enumerate(links):
            t=tempfile.mkdtemp()
            for g,_,_ in links:
                os.makedirs(os.path.dirname(os.path.join(t,g)),exist_ok=True); shutil.copy(os.path.join(real,g),os.path.join(t,g))
            n=link(f,sig,must); p=os.path.join(t,f); L=open(p,errors='replace').read().split('\n')
            if must:
                size=len(body(f,sig)[1].split('\n'))
                opening=L[n-1][:L[n-1].index('{')+1] if '{' in L[n-1] else L[n-1]
                L[n-1:n-1+size]=[opening+' todo!() }' if not f.endswith('.py') else opening+' pass']
            else: L=[l for l in L if not re.search(sig,l)]
            open(p,'w').write('\n'.join(L)); bm.B=t; planted+=1
            caught+= link(f,sig,must) is None
            bm.B=real; shutil.rmtree(t)
    print(f'SELFTEST caught {caught}/{planted} planted defects'); return caught==planted
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']: sys.exit(0 if selftest() else 1)
    res=[prove(r)[0] for r in (sys.argv[1:] or ROWS)]
    print(f'ROWS PROVEN {sum(res)}/{len(res)}'); sys.exit(0 if all(res) else 1)
