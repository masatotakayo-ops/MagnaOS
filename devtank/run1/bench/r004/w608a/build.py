#!/usr/bin/env python3
"""python3 build.py : E0009 master + E0007, E0008, E0010, E0011, E0012 and the trunk slots -> MASTER.md.
matrixlint runs after every step (ev/steps.txt); counts and transcripts are read from real runs."""
import json, os, re, subprocess, sys
W=os.path.dirname(os.path.abspath(__file__)); os.chdir(W); sys.dont_write_bytecode=True
import prove
B='/tmp/claude-0/s/810509977660/bench'
F=[f['id'] for f in json.load(open('../../spec/features.json'))]
src=open('ev/E0009_MASTER.md').read()
head=['id','status','comp','how','ev','note']
def cells(l): return [c.strip() for c in re.split(r'(?<!\\)\|', l.strip().strip('|'))]
R={}
for l in src.split('\n'):
    c=cells(l) if l.startswith('|') else []
    if len(c)==6 and c[0] in F: R[c[0]]=dict(zip(head,c))
assert len(R)==55
def refs(s): return [x.strip() for x in re.split(r'[;,]',s) if x.strip()]
def addref(i,*x):
    cur=refs(R[i]['ev']); R[i]['ev']='; '.join(cur+[a for a in x if a not in cur])
def line(path,rx):
    for n,l in enumerate(open(os.path.join(B,path),errors='replace'),1):
        if re.search(rx,l): return f'{path}:{n}'
    sys.exit(f'NO MATCH {path} {rx}')
def sed(out,items):
    """save 'path:line: text' for (label, path, regex)"""
    t=[]; r=[]
    for label,p,rx in items:
        x=line(p,rx); n=int(x.split(':')[-1]); r.append(x)
        t.append(f'{label}\n  {x}: {open(os.path.join(B,p),errors="replace").read().split(chr(10))[n-1].strip()[:170]}')
    open(out,'w').write('\n'.join(t)+'\n'); return r
TITLE='# MASTER: AURORA G1 INVENTORY (round 4)'
def matrix_text():
    return '\n'.join(['| id | status | component or AURORA service | interface used | evidence | note |','|---|---|---|---|---|---|']+
      ['| '+' | '.join([i]+[R[i][k] for k in head[1:]])+' |' for i in F])
steps=[]
def check(label):
    open('ev/.step.md','w').write(matrix_text())
    # step file sits in ev/, so relative refs resolve from the work folder
    open('.step.md','w').write(matrix_text())
    o=subprocess.run([sys.executable,'-B','ev/matrixlint.py','../../spec/features.json','.step.md'],capture_output=True,text=True).stdout.strip().split('\n')
    steps.append(f'{label}: {o[-1]}'); steps.extend('    '+x for x in o[:-1]); os.remove('.step.md'); os.remove('ev/.step.md')
# E0009 evidence now lives in this folder
for i in R:
    e=R[i]['ev']
    e=e.replace('bench/r001/w961d/ev/','ev/').replace('bench/r002/wf2fd/out/','ev/'); R[i]['ev']=e
    R[i]['note']=R[i]['note'].replace('bench/r001/w961d/ev/','ev/')
for i in F:
    R[i]['note']=R[i]['note'].replace('out/refs.txt','ev/proof/chains.txt'); R[i]['ev']='; '.join(x for x in refs(R[i]['ev']) if x!='out/refs.txt')
check('E0009 (evidence moved into ev/)')

# E0007: behaviour lines and the three Buzz gaps
for i in ('people','groups','agents'):
    l=[x for x in open('ev/E0007_matrix.md').read().split('\n') if x.startswith(f'| {i} |')][0]
    c=cells(l); R[i]['comp']=c[2]; R[i]['note']=c[5]; R[i]['ev']='; '.join(refs(c[4])); R[i]['ev']=R[i]['ev'].replace('ev/'+i+'.txt; ','')
    R[i]['ev']='; '.join(x for x in refs(R[i]['ev']) if x!=f'ev/{i}.txt')
e7={i:dict(R[i]) for i in ('people','groups','agents')}
check('E0007')

# E0008: workers, terminal, files, gate (gate keeps E0009's run renderer and takes E0008's reason)
M8={cells(l)[0]:cells(l) for l in open('ev/E0008_matrix.md').read().split('\n') if l.startswith('|') and cells(l)[0] in F}
for i in ('workers','terminal','files'):
    R[i]['note']=M8[i][5]; R[i]['comp']=M8[i][2]
    addref(i,*[x for x in refs(M8[i][4]) if x.split(':')[0].endswith(('.rs','.go','.py','.proto','.md')) and x!='noca_probe.py'])
R['terminal']['note']='not run here: the feature is a terminal inside an Incus project container, and Incus is not on this machine. agentd itself needs no KVM or Docker but is not built here (Rust crates not cached).'
R['files']['note']='not run here: needs Incus, because files across projects are read and written through Incus project containers, and Incus is not on this machine. Host roots are plain std::fs; cloudd is not built here (Rust crates not cached).'
addref('workers','ev/noca_probe.out.json','ev/noca_probe.py','ev/noca_approval.txt')
R['gate']['note']+=' Enforcement is a Caddy container on a macvlan over the Incus bridge (E0008): needs a Docker daemon and Incus.'
check('E0008')

# E0010: identity, membership, channel mapping (stronger: schema run here); E0007 lines are kept beside it
M10={cells(l)[0]:cells(l) for l in open('ev/E0010_matrix.md').read().split('\n') if l.startswith('|') and cells(l)[0] in F}
for i in ('people','agents','groups'):
    R[i]['comp']=M10[i][2]; R[i]['note']=M10[i][5]
    R[i]['ev']='; '.join(['ev/buzz_schema_output.txt']+refs(M10[i][4])+[x for x in refs(e7[i]['ev']) if x not in refs(M10[i][4])])
check('E0010')

# Slot 3: groups, DMs, agent members on Buzz (from source)
bm_=sed('ev/buzz_map.txt',[
 ('create channel: kind 9007, default type stream','buzz/crates/buzz-relay/src/handlers/side_effects.rs',r'fn create_channel_type\('),
 ('channel types','buzz/crates/buzz-core/src/channel.rs',r'^pub enum ChannelType'),
 ('type group is people only','buzz/crates/buzz-relay/src/handlers/groups.rs',r'requested == Some\(MemberRole::Bot\) \|\| agent_owner\.is_some\(\)'),
 ('DM cap constant','buzz/crates/buzz-db/src/store/dm.rs',r'pub const MAX_DM_PEOPLE: usize = 9'),
 ('DM cap counts people only','buzz/crates/buzz-relay/src/handlers/command_executor.rs',r'\.filter\(\|pk\| !agents\.contains_key'),
 ('DM cap enforced','buzz/crates/buzz-relay/src/handlers/command_executor.rs',r'if people > MAX_DM_PEOPLE'),
 ('add policy default anyone','buzz/migrations/0001_initial_schema.sql',r"channel_add_policy\s+channel_add_policy NOT NULL DEFAULT 'anyone'"),
 ('add policy set by the agent key, kind 10100','buzz/crates/buzz-relay/src/handlers/side_effects.rs',r'kind:10100 missing channel_add_policy field'),
 ('add policy enforced','buzz/crates/buzz-relay/src/handlers/channel_authz.rs',r'pub fn decide_channel_add_policy'),
 ('owner FK created','buzz/migrations/0001_initial_schema.sql',r'FOREIGN KEY \(community_id, agent_owner_pubkey\)'),
 ('owner FK dropped','buzz/migrations/0102_drop_tenant_reference_fks.sql',r'DROP CONSTRAINT users_community_id_agent_owner_pubkey_fkey')])
addref('groups',bm_[0],bm_[2],'ev/buzz_map.txt'); addref('people',bm_[3],bm_[4],bm_[5],'ev/buzz_map.txt'); addref('agents',bm_[6],bm_[7],bm_[8],bm_[10],'ev/buzz_map.txt')
R['people']['note']=("DMs hold at most 9 people, the caller included, and agents do not count, so the mockup picker must allow 8 other people (agents unlimited by this rule). "
 "Not run here: the relay needs Rust crates that are not cached. Missing: AURORA people service (Keycloak sign-in to Buzz key, key custody, client screen).")
R['agents']['note']=("Agent has its own key and owner and joins a channel with role bot. Add policy defaults to anyone: the AURORA bridge holds each agent key and publishes kind 10100 with owner_only. "
 "The owner foreign key was dropped (migration 0102), so the bridge must check the owner exists. Schema run here; relay not run here because Rust crates are not cached. Missing: bridge to agentd engines, categories.")
R['groups']['note']=("Map an AURORA Group to a private Buzz channel of type stream (chat) or forum, never type group, which refuses agents. Threads, canvases, forum votes exist. "
 "Schema run here; relay not run here because Rust crates are not cached. Missing: AURORA groups service and client screen.")
check('slot 3 mapping')

# Slot 1: six non-covered rows that named only an adopted component
six=[('people','Buzz + AURORA people service','buzz/crates/buzz-relay/src/router.rs',r'\.route\("/events"'),
 ('groups','Buzz channels + AURORA groups service','buzz/crates/buzz-core/src/kind.rs',r'KIND_NIP29_PUT_USER: u32'),
 ('channels','AgentVerse channels + AURORA notification service','AgentVerse-OS/agents/src/main.rs',r'\.route\("/agents/api/notify/channels"'),
 ('devices','AgentVerse PWA + Tauri + AURORA device service','AgentVerse-OS/agents/src/main.rs',r'\.route\("/agents/api/push/subscribe'),
 ('network','Tailscale + Headscale + AURORA network service','AgentVerse-OS/cloudd/src/api.rs',r'\.route\("/setup/tailscale/login"'),
 ('widgets','AgentVerse widget feed + AURORA widgets interface','AgentVerse-OS/cloudd/src/api.rs',r'\.route\("/widgets/feed"')]
x=sed('ev/slot_interfaces.txt',[(f'{i}: {c}',p,r) for i,c,p,r in six])
for (i,c,_,_),ref in zip(six,x):
    R[i]['comp']=c; addref(i,ref,'ev/slot_interfaces.txt')
    R[i]['how']+=f'; AURORA service calls {ref}'
check('slot 1 services')

# E0012: checked outside interface written into every non-covered row
T=[l.split('\t') for l in open('ev/interfaces.tsv').read().split('\n')[1:] if l]
for i in F:
    if R[i]['status']=='covered': continue
    mine=[t for t in T if t[0]==i]
    add=[]
    for f,c,name,p,ln,rx,via in mine:
        if c=='none': add.append(f'no interface in any base source (grep {rx.replace("|"," or ")})'); continue
        got=open(os.path.join(B,p),errors='replace').read().split('\n')[int(ln)-1]
        assert re.search(rx,got),(f,p,ln)
        name=name.replace('|',' or ')
        add.append(f'{name} [{c}{", behind proxy" if via!="-" else ""}] {p}:{ln}'); addref(i,f'{p}:{ln}')
    R[i]['how']+='. Checked: '+'; '.join(add)
check('E0012 interfaces')

# Reuse-first cache for every missing row: (clone, licence, verdict)
REUSE={'inbox':('leeguooooo__mail-use','MIT','partial: IMAP and Gmail read, triage, send by CLI and MCP; mail only, no Teams, Zoom, Webex, or Buzz merge'),
 'artifacts':('ether__etherpad','Apache-2.0','partial: versioned text documents only, no sheets, decks, or media'),
 'calendar':('natelindev__tsdav','MIT','partial: CalDAV client library; no Outlook or find-a-time'),
 'opcap':('callstack__agent-device','MIT','partial at most: drives apps on devices; no capability cards or score'),
 'autonomy':('openguardrails__openguardrails','Apache-2.0','partial: allow, deny, one-time approval policy for agent tool calls; earned trust levels not seen in its README'),
 'settings':('Flagsmith__flagsmith','BSD-3-Clause','no for the whole feature: flags and remote config; scopes, locks, undo not checked'),
 'admincenter':('hasinhayder__tyro-dashboard','MIT','no: Laravel package with its own users, a second stack beside Keycloak'),
 'orgchart':('whackyhack__Splunk-org-chart','Apache-2.0','no: a Splunk dashboard demo'),
 'integrations':('Vexa-ai__vexa','Apache-2.0','partial: meeting bots and transcripts for Teams and Zoom (and Meet); Webex only as a link keyword; no chat or mail'),
 'workspace':('egret-data__platform','Apache-2.0','no: a multi-tenant data platform'),
 'desktops':('Minidoracat__mcp-feedback-enhanced','MIT','no: unrelated search hit (feedback MCP server)'),
 'scapes':('programmersd21__wallr','MIT','no: Wayland wallpaper daemon, not usable in the web or Tauri client'),
 'events':('mohak34__opencode-notifier','MIT','no: plugin for another tool'),
 'fidelity':('americanexpress__jest-image-snapshot','Apache-2.0','test aid only: compares screenshots with the mockup; builds no interface'),
 'operability':('gonzaroman__acornix','MIT','no: Android shortcuts app')}
missing=[i for i in F if R[i]['status']=='missing']
assert sorted(missing)==sorted(REUSE),(missing)
rt=['| n | missing row | reuse-first candidate (ev/reuse/ID.json, clone under bench/reuse/repos) | licence | could it deliver? |','|---|---|---|---|---|']
for i in F:
    if i not in REUSE: continue
    c,lic,v=REUSE[i]; cl=f'../../reuse/repos/{c}'
    assert os.path.isdir(cl) and any(c.replace('__','/')==r['full_name'] for r in json.load(open(f'ev/reuse/{i}.json'))['results']),(i,c)
    rt.append(f'| {len(rt)-1} | {i} | {c.replace("__"," ")} | {lic} | {v} |')
    R[i]['note']+=f' Reuse-first: {c.split("__")[1]} ({lic}), {v}.'; addref(i,f'ev/reuse/{i}.json')
check('reuse-first')

# Covered rows: rerunnable proof; downgrade what cannot be proven
down=[]
RUN={'gate':'ev/proof/gate.txt','workers':'ev/proof/workers.txt','deskagent':'ev/proof/deskagent.txt','store':'ev/proof/store.txt'}
table=['| n | covered row | source chain proven | first link | run output | rerun |','|---|---|---|---|---|---|']
for i in F:
    if R[i]['status']!='covered': continue
    ok,pr=prove.prove(i,show=False) if i in prove.ROWS else (False,[])
    if not ok: R[i]['status']='partial'; R[i]['note']+=' Downgraded: proof chain failed.'; down.append(i); continue
    addref(i,*pr,'ev/proof/chains.txt',*([RUN[i]] if i in RUN else []))
    table.append(f'| {len(table)-1} | {i} | {len(pr)}/{len(prove.ROWS[i])} | {pr[0]} | {RUN.get(i,"source only")} | python3 prove.py {i} |')
R['deskagent']['note']=("Freefall gives the one session WebSocket (/v1/session) and its protocol test ran here. Skyfall is a standalone macOS app: a grep of its source finds no WebSocket, so this row rests on Freefall; "
 "an AURORA adapter for Skyfall has no identified interface yet. Desktop apps not run here: need a desktop session, and Skyfall needs macOS on Apple silicon.")
R['updates']['note']='not run here: needs a server install with systemd (this machine has none) to restart the service; apply and rollback file steps are in source.'
check('covered proofs')
# c001 round 4: desktop agent row, tool lists read from source and Freefall MCP run with a mock client
R['deskagent']['status']='partial'
R['deskagent']['comp']='Freefall (MCP, brain to client envelope) + Skyfall (MCP) + AURORA device bridge'
R['deskagent'][head[3]]='Freefall MCP, 9 tools: observe, run_task, task_status, tasks, act, point, decide, stop, set_mode. Skyfall MCP over stdio, 9 tools: look, click, type, press, scroll, drag, open, screenshot, stop'
R['deskagent']['note']=('Run here: a Freefall MCP act call reached a mock desktop client through the brain (dry run). Skyfall has a callable MCP interface (source only, not run here: needs macOS on Apple silicon), correcting the earlier row. '
 'Missing: AURORA services, namely a device bridge on each computer, because Skyfall takes calls only from the same user over a Unix socket; one brain per person with authentication in front, because a hand-started brain accepts a client with no credential and refuses MCP when two connect; '
 'and a check that the client is connected, because with none the MCP server silently opens a session on the brain host.')
R['deskagent']['ev']=''
addref('deskagent','toolcheck.txt','spike.txt','skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:160','skyfall/swift/Sources/SkyfallSession/AgentLink.swift:217',
 'freefall/src/freefall/mcp/__init__.py:146','freefall/src/freefall/mcp/__init__.py:119','freefall/src/freefall/server/__init__.py:148','freefall/src/freefall/server/__init__.py:206','freefall/protocol/freefall-protocol.v1.json:68')
check('c001 desktop agent')
open('ev/steps.txt','w').write('\n'.join(steps)+'\n')

# Slot 4 licences
lic=sed('ev/licence_slot.txt',[('livekit-agents hard dependency','agents/livekit-agents/pyproject.toml',r'"livekit-local-inference'),
 ('imported at module level','agents/livekit-agents/livekit/agents/inference/vad.py',r'^from livekit\.local_inference import'),
 ('the voice session imports inference','agents/livekit-agents/livekit/agents/voice/agent_session.py',r'^from \.\. import .*inference'),
 ('Buzz Redis pin','buzz/deploy/compose/compose.yml',r'image: redis:'),('Buzz silo pin','buzz/deploy/compose/compose.yml',r'image: pgsty/silo')])
for f,m in [('silo.LICENSE','AFFERO'),('redis-7.4.LICENSE','Server Side Public License'),('redis-7.2.LICENSE','Redistribution and use'),('valkey.LICENSE','BSD 3-Clause')]:
    assert m in open('ev/upstream/'+f).read(),f
gate=subprocess.run([sys.executable,'-B','licence_gate.py','bom.json'],capture_output=True,text=True,cwd='ev')
open('ev/licence_gate.out','w').write(gate.stdout)
bom=json.load(open('ev/bom.json'))

# assemble
n={s:sum(R[i]['status']==s for i in F) for s in ('covered','partial','missing')}
sec=lambda k: re.search(rf'(?ms)^## {k}\. .*?(?=^## |\Z)',src).group(0).rstrip()
s2=sec(2).replace('bench/r001/wf2c1/','ev/boundary/').replace('bench/r001/w55ef/','ev/boundary/')
s4=sec(4).replace('bench/r002/wf2fd/out/','ev/')
s4=re.sub(r'\| Buzz stack images.*\n?', '| Buzz stack images: pgsty/silo | AGPL-3.0 (ev/upstream/silo.LICENSE, fetched) | '+lic[4]+' | No as a separate unmodified service; offer its source when shipped. |\n| Buzz stack images: redis:7-alpine | floating 7.x tag; 7.4 and later are RSALv2 or SSPLv1 (ev/upstream/redis-7.4.LICENSE) | '+lic[3]+' | Do not ship as is: pin Redis 7.2 (BSD) or use Valkey (BSD-3-Clause). Compatibility with Buzz not run here. |\n', s4)
proofs=open('ev/proof/chains.txt').read().strip().split('\n')[-1]; self_=open('ev/proof/selftest.txt').read().strip()
gt=open('ev/proof/gate.txt').read().strip().split('\n')[-1]; wk=open('ev/proof/workers.txt').read().strip().split('\n')[-1].strip('= '); da=open('ev/proof/deskagent.txt').read().strip().split('\n')[-1]
pt=open('ev/pytest.txt').read(); summ=re.search(r"SUMMARY .*",pt).group(0)
out=f"""{TITLE}

Result: {n['covered']} covered, {n['partial']} partial, {n['missing']} missing, of 55. No feature has been shown impossible by any route; no kill criterion is met (AgentVerse is Apache-2.0; KVM hosting itself was not testable here). Downgraded by the proof run: {', '.join(down) or 'none'}.

Status rule: covered = run here, or it cannot run here for a hardware, daemon, or OS reason and a source chain shows it. Code that could run but was not built is partial. A source chain shows the source does it; it is not a run.
Paths: ev/ is beside this file; clone paths are relative to /tmp/claude-0/s/810509977660/bench. Merged: E0009, E0007, E0008, E0010, E0011, E0012 (matrixlint after each step: ev/steps.txt).

## 1. Gap matrix (L1, L4)

{matrix_text()}

{s2}

## 3. What ran here (L3)

| experiment | result (read from the saved output) | rerun from this folder |
|---|---|---|
| NOCA control tests, scripted model, no VM | {wk} | sh ev/noca_approval.sh |
| NOCA approval pause, real agent CLI, mock model (E0008) | without approve-tools 0 effects until answered; approve runs once, deny never; approve-tools runs with no pause | ev/noca_probe.py (venv in its header); saved ev/noca_probe.out.json |
| AgentVerse gate.rs renderer compiled with rustc | {gt} | sh ev/gate_spike.sh |
| Freefall protocol test | {da} | sh proofs.sh |
| Freefall MCP tools against its own brain and a mock client (c001) | act reaches the client; two clients refused; no client means a session on the brain host | spike.py, saved spike.txt |
| Freefall tests and SafetyGate demo (saved) | {summ} | ev/pytest.txt, ev/gate_demo.txt |
| Hover matchers on 46 strings written after reading the rules (E0006) | 9 of 32 effects held, 2 of 6 injections caught; full judge() not run | sh ev/hover/run.sh |
| AgentVerse boundary contract (static) | all routes classified, deny by default, relay equivalent | python3 -I ev/boundary/boundary.py |
| Buzz schema on PostgreSQL 16 (E0010) | 167 migrations, 0 failed; person and bot agent in one private channel; relay not run | sh ev/buzz_schema.sh |

## 4. Licences

{s4[s4.index(chr(10))+1:].strip()}

### 4.1 Can AURORA sell the bundle as is?

- livekit-local-inference is a hard install dependency of livekit-agents ({lic[0]}), imported at module level ({lic[1]}), and the voice session imports that package ({lic[2]}). It is not optional without forking. Meetings between people need only the LiveKit server and client SDKs, so AURORA can ship them without it. Agent participants built on livekit-agents carry its licence (Apache-2.0 AND LiveKit Model License): sellable, with the model licence duties. This reading rests on the saved package record (ev/upstream/livekit-local-inference.json), not on legal review.
- pgsty/silo is AGPL-3.0: sellable as a separate unmodified service with a source offer.
- Buzz pins {lic[3]} to redis:7-alpine: the bundle is NOT sellable as is under the licence gate. Pin Redis 7.2 or Valkey (not run here).

### 4.2 Licence gate (E0011)

Every part enters ev/bom.json with licence and mode (linked, service, host). The build blocks unknown licences, GPL or AGPL when linked, and source-available licences when AURORA ships them. Run: cd ev && python3 licence_gate.py bom.json ({gate.stdout.strip().split(chr(10))[-1]} on {len(bom)} rows; ev/licence_gate.out). The rows do not yet include the Redis and silo images. 978 store manifests carry no licence field, so no store app is preinstalled or bundled until it has a row.

## 5. Plan assumptions that fail

{sec(5)[sec(5).index(chr(10))+1:].strip()}
- Buzz channel type group refuses agents, so AURORA Groups map to channels (section 1, ev/buzz_map.txt).
- NOCA's pause holds tool calls, not effects, and Codex sandboxes never pause (E0008).
- Skyfall exposes no session WebSocket like Freefall's (grep of its source).

## 6. Proof of covered rows

Run: sh proofs.sh (about 30 s). {proofs}. {self_}. Limit: {sum(not m for l in prove.ROWS.values() for _,_,m in l)} of the {sum(map(len,prove.ROWS.values()))} links only assert that one non-comment line matches (routes and declarations); the rest assert calls inside the named block.

{chr(10).join(table)}

## 7. Reuse-first candidates for the missing rows

One cloned candidate per row from run1/bench/reuse; verdicts come from a README reading, nothing was built or run.

{chr(10).join(rt)}

## 8. Where entries disagreed, and what was kept

{sec(7)[sec(7).index(chr(10))+1:].strip()}
| Gate row: E0008 (not run here) and E0009 (renderer run here) | E0009 plus E0008's reason | a run outranks a reading |
| DM cap: E0007 says at most 9 people, so cap the picker at 8; E0010 silent | people only, agents do not count | command_executor.rs filters agents out before the cap |
| Groups: E0009 maps to kind 9007 "create group"; E0010 to channels | E0010 | kind 9007 creates a channel; the channel type named group is people only |
| people, agents, groups rows: E0007 and E0010 both rewrite them | E0010 text with E0007's behaviour lines added | E0010 ran the schema; E0007 found the DM cap and add policy |

## 9. Limits and open debts

Nothing new was built: Buzz relay, cloudd, agents, agentd, and LiveKit still need one shared build. Source chains assert the named block contains the call; they do not execute it. Interfaces marked Checked declare the call; sufficiency is not tested. Rust and npm dependency licences are not scanned.
"""
open('MASTER.md','w').write(out)
print(n, 'downgraded', down)
