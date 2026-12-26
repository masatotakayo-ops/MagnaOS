#!/usr/bin/env python3
"""python3 -B build.py : E0018 master + E0014 (wall, vscode) + one path:line per licence fact -> MASTER.md, licences.tsv"""
import csv, json, os, re, sys
W=os.path.dirname(os.path.abspath(__file__)); os.chdir(W)
B='/tmp/claude-0/s/810509977660/bench'; SRC='../../r003/w3751/MASTER.md'
F=[f['id'] for f in json.load(open('../../spec/features.json'))]
def ln(path,rx,nth=0):
    full=path if path.startswith('ev/') else os.path.join(B,path)
    hits=[n for n,l in enumerate(open(full,errors='replace'),1) if re.search(rx,l)]
    if len(hits)<=nth: sys.exit(f'NO MATCH {path} {rx}')
    return f'{path}:{hits[nth]}'
N='NOCA/'; CSV=N+'THIRD_PARTY_DEPENDENCIES.csv'; INV=N+'third_party/inventories/controllers/'
REL=INV+'RELEASE_DEPENDENCIES.csv'; REV=INV+'FULL_RELEASE_REVIEW.md'; A='AgentVerse-OS/'
apache=r'Apache License'; mit=r'^MIT License'
# fact = (component key, licence or UNVERIFIED, mode, saved-copy?, [refs], short words)
FACT={}
def fact(k,lic,refs,what='',saved=False): FACT.setdefault(k,[]).append((lic,refs,what,saved))
fact('agentverse','Apache-2.0',[ln(A+'LICENSE',apache),ln(A+'cloudd/Cargo.toml','^license')])
fact('agentverse','MIT',[ln(A+'agentd/Cargo.toml','^license')],'agentd manifest differs from the root file')
fact('agentverse','MPL-2.0 OR Apache-2.0',[ln(A+'desktop/package-lock.json',r'"license": "\(MPL-2.0 OR Apache-2.0\)"')],'DOMPurify in the desktop bundle, take Apache-2.0')
fact('agentverse','OFL-1.1',[ln(A+'desktop/public/fonts/OFL.txt','SIL OPEN FONT LICENSE Version 1.1')],'fonts')
fact('agentverse','EPL-2.0 OR GPL-3.0',[ln(A+'agents/ui/package-lock.json','EPL-2.0 OR GPL-3.0')],'elkjs linked in the agents UI, take EPL-2.0')
fact('noca','Apache-2.0',[ln(N+'LICENSE',apache)])
fact('noca','MPL-2.0',[ln(CSV,'^noVNC,')],'noVNC, locally modified')
for p in ['bash','ca-certificates','git','gnupg','iproute2','iptables','procps','rsync','util-linux','wget','Canonical Multipass','golangci-lint']:
    l=ln(CSV,'^'+re.escape(p)+','); lic=next(csv.reader([open(os.path.join(B,CSV)).read().split('\n')[int(l.split(':')[1])-1]]))[2]
    fact('noca-gpl',lic,[l],p+(' (build tool)' if p=='golangci-lint' else ' (host tool)' if 'Multipass' in p else ''))
for p in ['python3-websockify','websockify','BusyBox','D-Bus','GCC runtime','libgcrypt','libgpg-error',r'util-linux \(services v0.1.0 libblkid',r'util-linux \(services v0.1.0 libmount']:
    l=ln(CSV,'^'+p); lic=next(csv.reader([open(os.path.join(B,CSV)).read().split('\n')[int(l.split(':')[1])-1]]))[2]
    fact('noca-gpl',lic.split(';')[0],[l],p.replace('\\','').split(' (services')[0])
# agent image: the licence column says LicenseRef-Ubuntu-*, so read every copyright file
rows=list(csv.DictReader(open(os.path.join(B,N+'third_party/inventories/agent-image/SUMMARY.csv'))))
IMG=[]; ubu=0
for x in rows:
    if not x['Licenses'].startswith('LicenseRef-Ubuntu'):
        if re.search('GPL|MPL|EPL',x['Licenses']):
            IMG.append((x['Package'],x['Licenses'],ln(N+'third_party/inventories/agent-image/SUMMARY.csv','^'+x['Package']+',')))
        continue
    ubu+=1; f=N+x['LicenseFileLocation'].split(';')[0].strip()
    L=open(os.path.join(B,f),errors='replace').read().split('\n')
    hit=None
    for rx,name in [(r'^License:\s*.*\b(LGPL|GPL|MPL)',None),(r'common-licenses/(LGPL|GPL|MPL)',None),(r'GNU (Lesser |Library )?(General Public|GPL)',None)]:
        for n,l in enumerate(L,1):
            m=re.search(rx,l)
            if m: 
                tag=m.group(0).split(':',1)[1].strip() if rx.startswith('^License') else m.group(0).replace('common-licenses/','')
                hit=(x['Package'],tag,f'{f}:{n}'); break
        if hit: break
    if hit: IMG.append(hit)
# historical controller archives (PyInstaller binaries NOCA installs into target machines)
SVC=[]
for n,l in enumerate(open(os.path.join(B,REL),errors='replace'),1):
    c=next(csv.reader([l]),[])
    if len(c)>4 and re.search('GPL|MPL|EPL',c[4]): SVC.append((c[1],c[4],f'{REL}:{n}'))
fact('noca-services','GPL-3.0',[ln(REL,',mouseinfo,'),ln(INV+'RELEASE_CONTENTS.json','"mouseinfo"')],'mouseinfo frozen into computer-interaction-service, v0.1.0 archives')
fact('noca-services','GPL-3.0',[ln(REL,',readline,')],'readline inside the three Linux service binaries, v0.1.0')
fact('noca-services','UNVERIFIED',[ln(REV,'does not establish the outbound terms')],'NOCA says its Apache-2.0 does not set the terms of these service apps')
fact('noca-image','GPL-2.0',[next(r for p,t,r in IMG if p=='netbase')],f'{len(IMG)} added agent-image packages carry copyleft terms, table 4.2')
fact('openshell','Apache-2.0',[ln('OpenShell/LICENSE',apache),ln('OpenShell/Cargo.toml','^license')])
fact('freefall','MIT',[ln('freefall/LICENSE',mit),ln('freefall/pyproject.toml','^license')])
fact('hover','MIT',[ln('hover/LICENSE',mit),ln('hover/src-rust/Cargo.toml','^license')])
fact('skyfall','MIT',[ln('skyfall/LICENSE',mit)])
fact('skyfall','GPL-3.0',[ln('skyfall/THIRD_PARTY_NOTICES.md','eSpeak NG.*GPL-3.0')],'optional spoken reply data')
fact('skyfall','CC-BY-4.0',[ln('skyfall/THIRD_PARTY_NOTICES.md','CC-BY-4.0')],'speech model weights, attribution due')
fact('buzz','Apache-2.0',[ln('buzz/LICENSE',apache),ln('buzz/Cargo.toml','^license')])
pin=ln('buzz/deploy/compose/compose.yml','image: redis:')
fact('buzz-redis','SSPL',[ln('ev/saved/redis-7.4.LICENSE.txt','Server Side Public License'),pin],'stock tag redis:7-alpine resolves to 7.4, BLOCKS, pin 7.2 or Valkey',True)
fact('buzz-silo','AGPL-3.0',[ln('ev/saved/silo.LICENSE','AFFERO'),ln('buzz/deploy/compose/compose.yml','image: pgsty/silo')],'unmodified service',True)
fact('livekit','Apache-2.0',[ln('livekit/LICENSE',apache)])
fact('livekit-agents','Apache-2.0',[ln('agents/LICENSE',apache)])
fact('livekit-agents','LicenseRef-LiveKit-Model',[ln('agents/MODEL_LICENSE','LiveKit Model License'),ln('agents/livekit-agents/pyproject.toml','"livekit-local-inference')],'model terms')
fact('tauri','Apache-2.0',[ln('tauri/LICENSE.spdx','PackageLicenseDeclared: Apache'),ln('tauri/LICENSE-APACHE-2.0',apache)])
fact('tauri','MIT',[ln('tauri/LICENSE.spdx','PackageLicenseDeclared: MIT'),ln('tauri/LICENSE-MIT',mit)],'or MIT')
fact('tauri','MPL-2.0',[ln('tauri/crates/tauri-macos-sign/Cargo.toml','MPL-2.0')],'macOS signing crate, a build tool')
comp=A+'bootstrap/coder/docker-compose.yml'
fact('coder','AGPL-3.0',[ln('ev/saved/coder.LICENSE','AFFERO'),ln(comp,'image: ghcr.io/coder/coder')],'runs AgentVerse workspaces',True)
fact('komodo','GPL-3.0',[ln('ev/saved/komodo.LICENSE','GENERAL PUBLIC'),ln(A+'bootstrap/komodo/compose.env.template','KOMODO.*TAG|IMAGE_TAG|=2$')],'runs stacks',True)
fact('keycloak','Apache-2.0',[ln('ev/saved/keycloak.LICENSE',apache)],'not cloned',True)
fact('incus','UNVERIFIED',[ln(A+'bootstrap/install.sh','install-host.sh" incus')],'no licence file or line in the clones')
fact('tailscale','UNVERIFIED',[ln(A+'bootstrap/install.sh','tailscale.com/install.sh')],'no licence file or line in the clones; hosted control service')
fact('headscale','UNVERIFIED',[],'not in any clone')
fact('caddy','UNVERIFIED',[ln(A+'bootstrap/edge/docker-compose.yml','image: caddy')],'no licence file or line in the clones')
fact('code-server','UNVERIFIED',[ln(A+'templates/incus/main.tf','module "code-server"')],'remote module, floating version')
# ---- matrix
def cells(l): return [c.strip() for c in re.split(r'(?<!\\)\|', l.strip().strip('|'))]
src=open(SRC).read(); R={}
for l in src.split('\n'):
    c=cells(l) if l.startswith('|') else []
    if len(c)==6 and c[0] in F: R[c[0]]=c
assert len(R)==55
# E0014 (accepted): wall and vscode are partial
fix={cells(l)[0]:cells(l) for l in open('../../r003/wca60/bench/r002/wf2fd/MASTER.md') if l.startswith(('| wall |','| vscode |'))}
for i,c in fix.items():
    ev=c[4].replace('bench/r003/wca60/','../../r003/wca60/')
    R[i]=[i,c[1],c[2],c[3],ev,c[5]]
CLONE={'AgentVerse-OS/':'agentverse','NOCA/':'noca','OpenShell/':'openshell','freefall/':'freefall','hover/':'hover','skyfall/':'skyfall','buzz/':'buzz','livekit/':'livekit','agents/':'livekit-agents','tauri/':'tauri'}
NAME=[('AgentVerse','agentverse'),('NOCA','noca'),('OpenShell','openshell'),('Freefall','freefall'),('Hover','hover'),('Skyfall','skyfall'),('Buzz','buzz'),('LiveKit server','livekit'),('LiveKit agents','livekit-agents'),('Tauri','tauri'),('Keycloak','keycloak'),('Incus','incus'),('Tailscale','tailscale'),('Headscale','headscale'),('code-server','code-server')]
def keys(c):
    i,_,cp,how,ev,note=c; k=[]
    add=lambda *x:[k.append(y) for y in x if y not in k]
    for n,key in NAME:
        if n in cp: add(key)
    for e in re.split(r'[;,]\s*',ev):
        for pre,key in CLONE.items():
            if e.startswith(pre): add(key)
    if 'noca' in k: add('noca-gpl','noca-services','noca-image')
    if 'buzz' in k: add('buzz-redis','buzz-silo')
    if i in ('projects','terminal','vscode','files'): add('coder','incus')
    if i in ('store','flows'): add('komodo')
    if i in ('gate','passwords'): add('caddy')
    if i=='voice': add('livekit-agents')
    return k
def render(k):
    out=[]
    for lic,refs,what,saved in FACT[k]:
        tag=' (saved public copy, licence text not in clones)' if saved else ''
        out.append(f'{k}: {lic} {" + ".join(refs) if refs else "no-line"}{tag}'+(f' [{what}]' if what else ''))
    return out
def lic_cell(c):
    k=keys(c); o=[x for key in k for x in render(key)]
    if 'AURORA' in c[2]: o.append("aurora: own code, no third-party licence")
    return ' ;; '.join(o).replace('|','/')
table=['| id | status | component or AURORA service | licence facts (path:line) | interface used | evidence | note |','|---|---|---|---|---|---|---|']
for i in F:
    c=R[i]; table.append('| '+' | '.join([c[0],c[1],c[2],lic_cell(c),c[3],c[4],c[5]])+' |')
n={s:sum(R[i][1]==s for i in F) for s in ('covered','partial','missing')}
T=['| key | licence | path:line | what |','|---|---|---|---|']+[f'| {k} | {lic} | {" ; ".join(r) or "no-line"}{" (saved copy)" if s else ""} | {w} |' for k in FACT for lic,r,w,s in FACT[k]]
T2=['| agent-image package | first copyleft term found | path:line |','|---|---|---|']+[f'| {p} | {t} | {r} |' for p,t,r in IMG]
T3=['| v0.1.0 service component | licence | path:line |','|---|---|---|']+[f'| {p} | {t} | {r} |' for p,t,r in SVC]
def sec(num): return re.search(rf'(?ms)^## {num}\. .*?(?=^## |\Z)',src).group(0).rstrip()
head=src[:src.index('## 1.')].rstrip()
head=re.sub(r'Result: \d+ covered, \d+ partial, \d+ missing',f"Result: {n['covered']} covered, {n['partial']} partial, {n['missing']} missing",head).replace('round 3, merged','round 4, licences by line')
head=head.replace('Paths: ev/','Round 4 adds the licence column, applies E0014 (wall and vscode partial), and replaces section 4. Paths: ev/')
s4=f'''## 4. Licences, each with its line

Every row above carries its facts in the licence column. UNVERIFIED means no licence file or line for that part is in the clones: under E0011 the build must block it until one is recorded. "Saved public copy" means the licence text is under ev/saved/, not in a clone. This is an engineering reading, not legal advice.

### 4.1 Parts

{chr(10).join(T)}

### 4.2 Copyleft terms in the NOCA agent image additions

{ubu} of {len(rows)} packages are listed only as LicenseRef-Ubuntu, so the licence column of SUMMARY.csv does not show their terms. Each copyright file was read; the line below is the first that names GPL, LGPL, or MPL. A file can apply that term to part of the package only, so this is an upper bound.

{chr(10).join(T2)}

### 4.3 Copyleft components in the NOCA service archives (v0.1.0)

NOCA resolves the latest service release when no version is given (NOCA/internal/vm/service_packages.go:161), and these records describe v0.1.0 only, so the version actually installed may differ. AURORA must pin the services version and record its licences.

{chr(10).join(T3)}

### 4.4 What this changes

- The NOCA service archives have no established outbound licence and carry GPL-3.0 parts. They run as separate processes on the target machine, so they do not force AURORA code open, but AURORA may not ship them (air-gap bundle) until NOCA states the terms or AURORA builds its own archives from the Apache-2.0 sources without them.
- The earlier 19-row bill of materials has no row for these archives. With one added, the gate reports BLOCKED=1 (ev/gate_noca_services.txt).
- Buzz stock Redis stays a block (E0015); livekit-local-inference stays removable or usable inside LiveKit Agents (E0015).
'''
s6=re.sub(r'(?m)^\| \d+ \| (wall|vscode) \|.*\n?','',sec(6)).replace('Run: sh proofs.sh','Run in ../../r003/w3751: sh proofs.sh')+'\n\nwall and vscode are partial since round 4 (E0014), so 11 rows are covered; the counts in the paragraph above include their old chains.'
s3=sec(3).replace('rerun from this folder','rerun from ../../r003/w3751')
sections=[sec(2),s3,s4.rstrip(),sec(5),s6,sec(7),sec(8),sec(9)]
open('MASTER.md','w').write(head+'\n\n## 1. Gap matrix (L1, L4)\n\n'+'\n'.join(table)+'\n\n'+'\n\n'.join(sections).replace('Rust and npm dependency licences are not scanned.','Rust and npm dependency licences are not scanned beyond the lines in section 4.')+'\n')
open('licences.tsv','w').write(''.join(f'{k}\t{l}\t{";".join(r)}\t{w}\n' for k in FACT for l,r,w,s in FACT[k]))
print(n,'facts',sum(map(len,FACT.values())),'image-copyleft',len(IMG),'of',len(rows),'ubuntu-ref',ubu,'svc-copyleft',len(SVC))
