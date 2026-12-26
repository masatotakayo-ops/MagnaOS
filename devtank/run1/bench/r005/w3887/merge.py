#!/usr/bin/env python3
"""python3 merge.py : base_E0022.md + E0019, E0021, E0023, E0024, E0020 -> MASTER.md.
matrixlint and licence_lint run after every step (ev/steps.txt). Counts and quoted output come from real files."""
import csv, json, re, subprocess, sys, os
W=os.path.dirname(os.path.abspath(__file__)); os.chdir(W); sys.dont_write_bytecode=True
import licence_lint as LL
F=[f['id'] for f in json.load(open('../../spec/features.json'))]
src=open('base_E0022.md').read().split('\n'); steps=[]
def cells(l): return [c.strip() for c in l.strip().strip('|').split('|')]
def row(i):
    n=[k for k,l in enumerate(src) if l.startswith(f'| {i} |') and len(cells(l))==6]; assert len(n)==1,(i,n); return n[0]
def put(i,**kw):
    n=row(i); c=cells(src[n])
    for k,v in kw.items(): c[{'status':1,'comp':2,'how':3,'ev':4,'note':5}[k]]=v
    src[n]='| '+' | '.join(c)+' |'
def get(i,k): return cells(src[row(i)])[{'status':1,'comp':2,'how':3,'ev':4,'note':5}[k]]
def addev(i,*x):
    cur=[a.strip() for a in get(i,'ev').split(';')]; put(i,ev='; '.join(cur+[a for a in x if a not in cur]))
def check(label):
    t='\n'.join(src); open('.step.md','w').write(t)
    o=subprocess.run([sys.executable,'-B','ev/matrixlint.py','../../spec/features.json','.step.md'],capture_output=True,text=True).stdout.strip().split('\n')
    os.remove('.step.md')
    bad,facts,_,_=LL.lint(t)
    steps.append(f'{label}: {o[-1]} ; licence facts {facts}, unsupported {len(bad)}'); steps.extend('    '+x for x in o[:-1]); steps.extend(f'    licence line {b[0]}: {b[1]}' for b in bad)
def rd(p): return open(p,errors='replace').read()
check('base E0022')

SKY='skyfall/swift/Sources/'
# E0019: both tool lists, device bridge, one brain per person, connected-client check
for f in ('toolcheck.txt','spike.txt'): assert rd('ev/r5/'+f).strip(), f
put('deskagent',status='partial',comp='Freefall (MCP, brain to client envelope) + Skyfall (MCP) + AURORA Device Bridge',
 how='Freefall MCP, 9 tools: observe, run_task, task_status, tasks, act, point, decide, stop, set_mode. Skyfall MCP over stdio, 9 tools: look, click, type, press, scroll, drag, open, screenshot, stop (table 1.1)')
addev('deskagent','ev/r5/toolcheck.txt','ev/r5/spike.txt',SKY+'SkyfallSession/AgentRelay.swift:145',SKY+'SkyfallSession/AgentRelay.swift:160',SKY+'SkyfallSession/AgentLink.swift:217',
 'freefall/src/freefall/mcp/__init__.py:146','freefall/src/freefall/mcp/__init__.py:119','freefall/src/freefall/server/__init__.py:148','freefall/src/freefall/server/__init__.py:206','freefall/protocol/freefall-protocol.v1.json:68')
put('deskagent',ev='; '.join(x for x in get('deskagent','ev').split('; ') if x!='skyfall/swift/Package.swift:7'))
put('deskagent',note='Run here: a Freefall MCP act call reached a mock desktop client through the brain (dry run); with no client the MCP server silently opened a session on the brain host. Skyfall has a callable MCP interface (source only). Missing: one AURORA Device Bridge per computer, one authenticated brain per person, and a connected-client check. Not run here: Skyfall needs macOS on Apple silicon.')
check('E0019 tool lists')

# E0021: settings and Admin center split
split=list(csv.DictReader(open('ev/split.tsv'),delimiter='\t')); admin=list(csv.DictReader(open('ev/admin.tsv'),delimiter='\t'))
chg=rd('../../r004/wf96e/CHANGES.txt').split('\n')
for i,lic in (('settings','run1:bench/reuse/repos/Flagsmith__flagsmith/LICENSE.md:3'),('admincenter','run1:bench/reuse/repos/hasinhayder__tyro-dashboard/LICENSE:1')):
    c=cells([l for l in chg if l.startswith(f'| {i} |')][0])
    if i=='admincenter': c[5]+=' Reuse-first: tyro-dashboard (MIT), no: a second user stack beside Keycloak.'
    put(i,status=c[1],comp=c[2],how=c[3],ev=c[4],note=c[5]+f' [lic: {lic}]')
check('E0021 settings split')

# E0023: closed tool list, one step per gate decision, bypass
put('deskagent',how=get('deskagent','how')+'. Relay on the device: forwards only listed tools and one step line per gate decision; refuses freefall_run_task, point, decide, set_mode, and the point and task add lines inside freefall_act')
addev('deskagent','ev/r5/desk_probe.txt','freefall/src/freefall/mcp/__init__.py:145','freefall/src/freefall/mcp/__init__.py:230',SKY+'SkyfallSession/AgentLink.swift:19',SKY+'SkyfallSession/AgentLink.swift:89')
put('deskagent',note=get('deskagent','note')+' The relay check run here: 11 refused calls reached the app 0 times and 5 allowed calls arrived unchanged, but any same-user process can skip the relay (run_task over the socket was accepted). MCP returns a task id, not the step plan the architecture describes.')
check('E0023 closed tool list')

# E0024: Device Bridge transport, wall, workers Watch, personal
put('deskagent',how=get('deskagent','how')+'. Transport: loopback relay ws://127.0.0.1 /v1/session for Freefall, stdio client of Skyfall --mcp')
addev('deskagent','ev/r5/desk.txt',SKY+'SkyfallApp/main.swift:33',SKY+'SkyfallSession/AgentRelay.swift:101','freefall/clients/core/src/transport.rs:54')
put('deskagent',note=get('deskagent','note')+' Neither agent reaches the server as shipped: the Freefall Windows and Linux client rule refuses any brain that is not on the same machine (verbatim rule run here); the Mac app takes a wss URL (source only). A loopback relay to the real brain returned session.created with no sign-in asked, so the Bridge must add TLS and sign-in. Skyfall approvals are clicks on the Mac, so Decide cannot approve its steps.')
put('wall',comp='NOCA VM dashboard + AURORA wall service')
addev('wall','NOCA/internal/vmdashboard/types.go:25','ev/r5/desk.txt')
put('wall',note='not run here: needs running target VMs (KVM). Lists target VMs only: VMView has six VM fields, none for worker, agent, task, or held state, which the mockup wall shows and counts; the dashboard listens on loopback. Downgraded to partial (E0013, E0014, E0024). Missing: the AURORA wall service that joins VM, sandbox, and task records.')
addev('workers','NOCA/internal/vmdashboard/server.go:57')
put('workers',note=get('workers','note').rstrip('.')+'. Watch is the noVNC proxy /ws/vm to the target VM (not run here); the screen is in that VM, not inside the OpenShell sandbox, which holds the agent (NOCA/README.md:32).')
put('personal',how=get('personal','how').split(' Checked:')[0], ev=get('personal','ev').replace('; buzz/crates/buzz-relay/src/router.rs:535',''))
check('E0024 Device Bridge and row re-check')

# E0020: NOCA service archives in the bill of materials
e20=rd('ev/e0020/MASTER_E0020.md')
def section(n): return re.search(rf'(?ms)^### {n} .*?(?=^##|\Z)',e20).group(0).rstrip().split('\n',1)[1].strip().replace('this is an upper bound.','this is an upper bound. [lic: NOCA/third_party/licenses/ubuntu/adduser@3.137ubuntu1/copyright:19, NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:9, NOCA/third_party/inventories/agent-image/SUMMARY.csv:12]')
new={"name":"noca-service-archives","licence":"LicenseRef-outbound-not-established","mode":"service","distributed":True,"modified":False,
 "evidence":"/tmp/claude-0/s/810509977660/bench/NOCA/third_party/inventories/controllers/FULL_RELEASE_REVIEW.md","pattern":"does not establish the outbound terms"}
gate={}
for k in ('stock','override'):
    b=[x for x in json.load(open(f'ev/bom_{k}.json')) if x['name']!=new['name']]+[new]
    json.dump(b,open(f'ev/bom_{k}.json','w'),indent=1)
    o=subprocess.run([sys.executable,'-B','licence_gate.py',f'bom_{k}.json'],capture_output=True,text=True,cwd='ev').stdout.strip().split('\n')
    gate[k]=(len(b),o[-1],[x for x in o if x.startswith('BLOCK ')])
open('ev/licence_gate.out','w').write(''.join(f'## {k}\n'+'\n'.join(v[2])+f'\n{v[1]}\n' for k,v in gate.items()))
def sub(old,new_):
    t='\n'.join(src); assert t.count(old)==1,(old,t.count(old)); src[:]=t.replace(old,new_).split('\n')
res=[l for l in src if l.startswith('Result: stock:')]; assert len(res)==1
sub(res[0],f"Result: stock: {gate['stock'][1]} on {gate['stock'][0]} rows; override: {gate['override'][1]} on {gate['override'][0]} rows (ev/licence_gate.out). The block left after the Redis override is the NOCA service archives (4.5).")
sub('### 4.3 Can AURORA sell the bundle as is?','### 4.3 Can AURORA sell the bundle as is?\n\n- Not if the air-gapped bundle carries NOCA\'s v0.1.0 service archives: NOCA says its own licence does not set their outbound terms (NOCA/third_party/inventories/controllers/FULL_RELEASE_REVIEW.md:76), and they hold GPL-3.0 parts (4.5). Ship without them, or build them from source without those parts. [lic: NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv:118]')
sub('## 5. Plan assumptions that fail',"### 4.5 NOCA service archives and agent image (E0020)\n\n#### Agent image additions\n\n"+section('4.2')+"\n\n#### Service archives\n\n"+section('4.3')+"\n\nNot verified in any clone (no licence line): Incus, Caddy, Tailscale, Headscale, and code-server. Under the gate they are unknown until a licence is recorded, and the bill of materials above has no row for them yet.\n\n## 5. Plan assumptions that fail")
check('E0020 NOCA archives')

# carried-in detail for (a), (b), (c)
tc=rd('ev/r5/toolcheck.txt').split('\n')
sky=[(m[1],m[2],m[3]) for l in tc if (m:=re.match(r'  (\w+)\s+(read|ACT)\s+declared (\S+)',l))]
ff=[(m[1],m[2]) for l in tc if (m:=re.match(r'  (freefall_\w+)\s+op \w+\s+declared (\S+)',l))]
assert len(sky)==9 and len(ff)==9
t11=['### 1.1 Desktop agent MCP tool lists (read from source; E0019, E0023, E0024)','','| tool | kind | declared at | relay |','|---|---|---|---|']
t11+=[f'| Skyfall tool {n} | {k} | {SKY}SkyfallSession/{p} | listed by the relay contract; gate decides |' for n,k,p in sky]
ref={'freefall_run_task','freefall_point','freefall_decide','freefall_set_mode'}
t11+=[f'| {n} | MCP | freefall/src/freefall/mcp/{p} | {"refused" if n in ref else "forwarded"} |' for n,p in ff]
t11+=['','Skyfall was not run here (needs macOS). Freefall\'s real MCP server listed its 9 tools here. architecture.md:382 lists 7 Skyfall tools and omits drag and screenshot. MCP is local only: stdio, loopback, or a Unix socket.']
v={'H':'held','P':'partly'}
def clean(s): return s.replace('|',' or ')
t12=['### 1.2 Settings split between Keycloak, AgentVerse, and others (E0021)','',
 f"Of {len(split)} mockup settings: {sum(x['verdict']=='H' for x in split)} held, {sum(x['verdict']=='P' for x in split)} partly, {sum(x['verdict']=='A' for x in split)} AURORA only (ev/split.tsv; Keycloak entries are documentation, not run).",'',
 '| setting | holder | verdict | call or source line | what is missing |','|---|---|---|---|---|']
t12+=[f"| setting {x['key']} | {x['held_by']} | {v[x['verdict']]} | {clean(x['evidence'])} | {clean(x['missing'] or '') or '-'} |" for x in split if x['verdict']!='A']
t12+=['',f'Admin center, {len(admin)} pages:','','| page | Keycloak (documentation, not run) | AgentVerse or Buzz | AURORA writes |','|---|---|---|---|']
t12+=[f"| admin page {x['page']} | {clean(x[list(x)[1]])} | {clean(x['agentverse_or_buzz'])} | {clean(x['aurora_writes'])} |" for x in admin]
smp=rd('ev/r5/sample.txt') if os.path.exists('ev/r5/sample.txt') else ''
t13=['### 1.3 Eight-row re-check (E0024)','',
 'E0024 drew eight rows and found two faults: workers claimed Watch with no live-view line, and personal cited router.rs:535 for "one user", which that line does not say. Both fixes are in the matrix above. Its sample script, run on this file (ev/r5/sample.txt), prints:','','```',
 *[l for l in smp.split('\n') if l.startswith(('sample','OK','FAIL','rows failed'))],'```','',
 'The script looks for the word settings on each settings citation and reads clone paths only, so the backups route, the update-channel route, and the ev/ files fail its word test. merge_check.py opens the two AgentVerse routes and finds what they claim; the Keycloak lines are path keys in the saved OpenAPI file (documentation, not run).']
sub('## 2. AgentVerse base (L2)','\n'.join(t11+['']+t12+['']+t13)+'\n\n## 2. AgentVerse base (L2)')

def last(f,rx): return [l for l in rd('ev/r5/'+f).split('\n') if re.search(rx,l)][-1].strip()
sub('| Buzz schema on PostgreSQL 16 (E0010)',"\n".join([
 f"| Desktop tool chains from source (E0019) | {last('toolcheck.txt','broken chains')} | python3 toolcheck.py (sh rerun.sh) |",
 f"| Settings and Admin center split checks (E0021) | {last('settings_check.txt','^CHECKS')}; {last('settings_self.txt','SELFTEST')} | sh rerun.sh |",
 f"| Closed tool list relay against the real Freefall MCP server (E0023) | {last('desk_probe.txt','11 refused')[2:].strip()}; {last('desk_probe.txt','bypass')[2:].strip()} | sh rerun.sh |",
 f"| Loopback relay to the real Freefall brain (E0024) | {last('desk.txt','reply through relay')}; {last('desk.txt','^REFUSE ws://')[:60]} | sh rerun.sh (needs a non-loopback address) |",
 '| Buzz schema on PostgreSQL 16 (E0010)']))
sub("- Skyfall exposes no session WebSocket like Freefall's (grep of its source).",
 "- Skyfall has no session WebSocket like Freefall's; it serves MCP over stdio (corrects E0018 and the earlier text).\n- Neither desktop agent reaches the server as shipped: AURORA writes the Device Bridge (E0024).\n- A relay on the device is not a boundary against other processes of the same user (E0023).\n- NOCA's dashboard lists VMs, not workers: AURORA writes the wall service (E0024).\n- The mockup labels 25 settings with an adopted component that does not hold them (E0021).")
n={s:sum(get(i,'status')==s for i in F) for s in ('covered','partial','missing')}
sub('## 9. Limits and open debts',"""| Covered count: E0022 10-30-15, E0023 12-28-15, E0024 and E0020 11-29-15 | 10-30-15 | E0023 and E0024 were built on E0018, which lacked the E0014 vscode downgrade: templates/incus/main.tf:207 only declares a remote module, so vscode stays partial. |
| wall: E0021 and E0023 copies say covered | partial (E0014, E0024) | VMView (NOCA/internal/vmdashboard/types.go:25) has no worker, agent, or task field. |
| Desktop route: E0023 filters MCP calls, E0024 relays the session WebSocket | both, as one AURORA Device Bridge | They answer different questions. Inference, not tested: the E0023 filter reads MCP tool calls, so frames on the E0024 session relay would bypass it; the Bridge must gate both paths or use only MCP. |
| Desktop service name: E0019 device bridge, E0023 desk relay, E0024 Device Bridge | Device Bridge | one service on each computer |
| settings and admincenter: E0012 route list, E0021 split | E0021 | it covers all 92 settings and 13 pages and names what each holder lacks |
| Licence gate: E0022 BLOCKED=0 with the Redis override, E0020 BLOCKED=1 | E0020 row added | NOCA's own review says its licence does not set the archives' terms |

## 9. Limits and open debts""")
sub(src[0], '# MASTER: AURORA G1 INVENTORY (round 5, desktop tools, settings split, archives merged)')
res=[l for l in src if l.startswith('Result: 10 covered')]; assert len(res)==1
sub(res[0], f"Result: {n['covered']} covered, {n['partial']} partial, {n['missing']} missing, of {len(F)}. No feature has been shown impossible by any route; no kill criterion is met (AgentVerse is Apache-2.0; KVM hosting itself was not testable here). [lic: AgentVerse-OS/LICENSE:2] Licence gate: stock {gate['stock'][1]}, with the Redis override {gate['override'][1]} (NOCA service archives).")
sub('Merged: E0009, E0007, E0008, E0010, E0011, E0012 (matrixlint after each step: ev/steps.txt).','Merged: E0009, E0007, E0008, E0010, E0011, E0012, E0014, E0015, E0017, E0022, then E0019, E0021, E0023, E0024, and E0020 (lint after each step: ev/steps.txt). Rerun outputs: ev/r5/.')
sub('Rust and npm dependency licences are not scanned.','Rust and npm dependency licences are not scanned. Not rerun this round: the Keycloak and Buzz steps and the E0022 covered-row runs other than proofs.sh. The E0023 and E0024 relays are spikes with no TLS or sign-in; Skyfall and the Mac app were not run.')
check('sections carried in')
open('ev/steps.txt','w').write('\n'.join(steps)+'\n'); open('MASTER.md','w').write('\n'.join(src)); print(n, {k:v[1] for k,v in gate.items()}); print(open('ev/steps.txt').read())
