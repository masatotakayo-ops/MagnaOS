#!/usr/bin/env python3
"""Verifies map.py against Keycloak's OpenAPI and the bench clones; writes split.tsv and admin.tsv."""
import json,os,re,sys,glob,collections
from map import *
here=os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
B=os.environ.get('BENCH','/tmp/claude-0/s/810509977660/bench')
kc=json.load(open('keycloak-openapi.json'))
lines=open('keycloak-openapi.json').read()
dump=json.load(open('mockup_dump.json')); bad=[]; n=0
def check(c):
    global n; n+=1
    if isinstance(c,tuple):
        _,f,rx=c
        for i,l in enumerate(open(os.path.join(B,f),errors='replace'),1):
            if re.search(rx,l): return f'{f}:{i}'
        bad.append(f'no match {rx} in {f}'); return 'FAIL'
    m,rest=c[3:].split(' ',1); path,_,field=rest.partition('#')
    if m not in kc['paths'].get(path,{}): bad.append('keycloak path missing '+c); return 'FAIL'
    if field:
        s,p=field.split('.')
        if p not in kc['components']['schemas'][s]['properties']: bad.append('keycloak field missing '+c); return 'FAIL'
    return f'Keycloak doc: {m.upper()} {path}'+(f' [{field}]' if field else '')
rows=[]; 
for d in dump['defs']:
    k=d['key']
    v,h,cs,miss=MAP.get(k,('A','AURORA',[],''))
    rows.append((k,d['label'],d['source'],v,h,'; '.join(check(c) for c in cs),miss))
for k in MAP:
    if k not in {r[0] for r in rows}: bad.append('mapped key not in mockup '+k)
open('split.tsv','w').write('key\tlabel\tmockup_source\tverdict\theld_by\tevidence\tmissing\n'+''.join('\t'.join(r)+'\n' for r in rows))
c=collections.Counter(r[3] for r in rows)
print(f'SETTINGS {len(rows)}: held {c["H"]}, partly {c["P"]}, AURORA only {c["A"]}')
for h in ('Keycloak','AgentVerse'):
    print(f'  {h}: held {sum(r[4]==h and r[3]=="H" for r in rows)}, partly {sum(r[4]==h and r[3]=="P" for r in rows)}')
named=[r for r in rows if r[2]!='AURORA']
ADOPTED={'AgentVerse','Keycloak','LiveKit','Tauri','Freefall','Skyfall','NOCA','Buzz'}
adopted=[r for r in named if r[2] in ADOPTED]
unbacked=[r for r in adopted if r[3]=='A' or r[4]!=r[2]]
other=[r for r in named if r[2] not in ADOPTED]
print(f'MOCKUP SOURCE LABELS naming a non-AURORA holder: {len(named)}; naming an adopted component: {len(adopted)}, of which not held there: {len(unbacked)}')
print(f'  other labels (vendors, demo apps, Tailscale not cloned, ElevenLabs not adopted): {len(other)}')
for s,m in sorted(collections.Counter(r[2] for r in unbacked).items()): print(f'  {s}: {m} -> '+', '.join(r[0] for r in unbacked if r[2]==s))
for label,dirs,rx in ABSENT:
    hits=[]
    for d in dirs:
        for root,_,fs in os.walk(os.path.join(B,d)):
            for f in fs:
                if f.endswith(('.rs','.go')) and 'test' not in f:
                    for i,l in enumerate(open(os.path.join(root,f),errors='replace'),1):
                        if re.search(rx,l,re.I): hits.append(f'{os.path.relpath(os.path.join(root,f),B)}:{i}: {l.strip()[:90]}')
    print(f'ABSENT {label}: {len(hits)} hits'); [print('   ',h) for h in hits[:4]]
mans=glob.glob(os.path.join(B,'AgentVerse-OS/store/*/manifest.yaml'))
withs=sum(bool(re.search(r'^settings:\s*\n- ',open(m).read(),re.M)) for m in mans)
print(f'APP settings: {withs} of {len(mans)} store manifests declare at least one (environment variables, written by PUT /api/apps/{{name}}/settings)')
for k,a in STORE.items():
    man=os.path.join(B,'AgentVerse-OS/store',a,'manifest.yaml'); t=open(man).read()
    env=re.findall(r'^- env: (\S+)',t,re.M)
    print(f'APP {k}: store/{a} declares settings {env}')
ar=[]
assert {p['id'] for p in dump['pages']}==set(ADMIN), 'admin pages differ'
for p in dump['pages']:
    kk,av,au=ADMIN[p['id']]
    ar.append((p['id'],'; '.join(check(c) for c in kk) or '-','; '.join(check(c) for c in av) or '-',au))
open('admin.tsv','w').write('page\tkeycloak (documentation, not run)\tagentverse_or_buzz\taurora_writes\n'+''.join('\t'.join(r)+'\n' for r in ar))
print(f'ADMIN pages {len(ar)}: with a Keycloak call {sum(r[1]!="-" for r in ar)}, with AgentVerse or Buzz {sum(r[2]!="-" for r in ar)}, with neither {sum(r[1]=="-" and r[2]=="-" for r in ar)}')
u=kc['components']['schemas']['UserRepresentation']['properties']
print('Keycloak user has manager field:',any('manager' in x.lower() for x in u),'| authz or licence paths:',sum(bool(re.search('authz|licen|seat',x)) for x in kc['paths']))
print(f'CHECKS {n}, failed {len(bad)}'); [print('  ',x) for x in bad]
sys.exit(1 if bad else 0)
