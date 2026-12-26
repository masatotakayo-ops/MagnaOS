#!/usr/bin/env python3
"""python3 -B merge_check.py [MASTER.md] : did each accepted entry survive the merge, and do its cited lines say so?
CLAIM = text that must be in that feature's row (or section). CITE = a clone or ev line that must hold a token.
Plants: every claim removed once, every cited line number shifted. It reads text; it runs no component."""
import os, re, sys
W=os.path.dirname(os.path.abspath(__file__)); B='/tmp/claude-0/s/810509977660/bench'
S='skyfall/swift/Sources/'; M='freefall/src/freefall/mcp/__init__.py'
CLAIM=[('E0019','deskagent','connected-client check'),('E0019','deskagent','one authenticated brain per person'),('E0019','deskagent','freefall_|observe, run_task'),
 ('E0021','settings','8 are held today'),('E0021','admincenter','Keycloak, Buzz, and AgentVerse'),('E0021','*','\\| setting me\\.name \\| Keycloak'),('E0021','*','\\| admin page signin \\|'),
 ('E0023','deskagent','11 refused calls reached the app 0 times'),('E0023','deskagent','can skip the relay'),('E0023','*','\\| freefall_run_task \\|.*refused'),
 ('E0024','deskagent','session\\.created'),('E0024','wall','none for worker, agent, task'),('E0024','workers','/ws/vm'),('E0024','*','E0024 drew eight rows'),
 ('E0020','*','does not set their outbound terms'),('E0020','*','\\| mouseinfo \\| GPL-3.0-or-later'),('E0014','vscode','\\| partial \\|')]
CITE=[(S+'SkyfallSession/AgentRelay.swift',101,'tools/list'),(S+'SkyfallSession/AgentRelay.swift',145,'var tools'),(S+'SkyfallSession/AgentRelay.swift',160,r'tool\('),
 (S+'SkyfallSession/AgentLink.swift',19,'enum Tool.*drag'),(S+'SkyfallSession/AgentLink.swift',89,r'agents\.sock'),(S+'SkyfallSession/AgentLink.swift',217,'getpeereid'),
 (S+'SkyfallApp/main.swift',33,'"--mcp"'),('freefall/clients/core/src/transport.rs',54,'is_loopback'),(M,119,'local'),(M,145,r'tool\(\)'),(M,146,'freefall_observe'),(M,230,'127.0.0.1'),
 ('freefall/src/freefall/server/__init__.py',148,'owner_only'),('freefall/src/freefall/server/__init__.py',206,'offline'),('freefall/protocol/freefall-protocol.v1.json',68,'Envelope'),
 ('NOCA/internal/vmdashboard/types.go',25,'type VMView'),('NOCA/internal/vmdashboard/server.go',57,'/ws/vm'),
 ('NOCA/third_party/inventories/controllers/RELEASE_DEPENDENCIES.csv',118,'(?i)mouseinfo.*GPL-3'),('NOCA/third_party/inventories/controllers/FULL_RELEASE_REVIEW.md',76,'outbound terms'),
 ('AgentVerse-OS/cloudd/src/api.rs',260,'/backups'),('AgentVerse-OS/cloudd/src/api.rs',281,'/settings/desktop'),('AgentVerse-OS/cloudd/src/api.rs',289,'/updates/channel'),('AgentVerse-OS/agents/src/main.rs',117,'/agents/api/settings')]
def row(t,i):
    if i=='*': return t
    return '\n'.join(l for l in t.split('\n') if l.startswith(f'| {i} |'))
def claims(t): return [c for c in CLAIM if not re.search(c[2],row(t,c[1]))]
def cites(t,shift=0):
    bad=[]
    for p,n,rx in CITE:
        L=open(os.path.join(B,p),errors='replace').read().split('\n')
        if f'{p}:{n}' not in t: bad.append((p,n,'not cited'))
        elif not (0<n+shift<=len(L) and re.search(rx,L[n+shift-1])): bad.append((p,n,'line does not say '+rx))
    return bad
t=open(sys.argv[1] if len(sys.argv)>1 else os.path.join(W,'MASTER.md')).read()
c=claims(t); k=cites(t)
for x in c: print('LOST  ',x[0],x[1],x[2])
for x in k: print('CITE  ',f'{x[0]}:{x[1]}',x[2])
caught=0
for x in CLAIM:
    d=re.sub(x[2],'PLANT',row(t,x[1])); damaged=t.replace(row(t,x[1]),d) if x[1]!='*' else d
    caught+=x in claims(damaged)
moved=len(cites(t,40))
print(f'claims {len(CLAIM)-len(c)}/{len(CLAIM)} kept; citations {len(CITE)-len(k)}/{len(CITE)} say the claim; planted removals caught {caught}/{len(CLAIM)}; shifted by 40 lines flagged {moved}/{len(CITE)}')
sys.exit(1 if c or k else 0)
