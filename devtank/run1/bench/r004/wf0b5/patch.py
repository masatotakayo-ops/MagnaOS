#!/usr/bin/env python3
"""python3 patch.py : E0018 MASTER.md (r003/w3751) + four rows -> master/MASTER.md. Idempotent."""
import os,re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('../../r003/w3751/MASTER.md').read().split('\n')
def cells(l): return [c.strip() for c in l.strip().strip('|').split('|')]
def edit(i,fn):
    hit=0
    for n,l in enumerate(s):
        c=cells(l) if l.startswith(f'| {i} |') else []
        if len(c)==6: fn(c); s[n]='| '+' | '.join(c)+' |'; hit+=1
    assert hit==1,(i,hit)
def desk(c):
    c[1]='partial'; c[2]='Freefall + Skyfall + AURORA Device Bridge'
    c[3]='Device side: ws://127.0.0.1 /v1/session relay for Freefall; stdio MCP client of Skyfall --mcp (look, click, type, press, scroll, drag, open, screenshot, stop)'
    c[4]+='; skyfall/swift/Sources/SkyfallApp/main.swift:33; skyfall/swift/Sources/SkyfallSession/AgentLink.swift:19; skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:101; freefall/clients/core/src/transport.rs:54; ev/desk.txt'
    c[5]=('Skyfall HAS an interface (corrects E0018): an MCP server over stdio, source only, not run here (macOS). Freefall brain ran here and answered session.create through a loopback relay. '
      'Missing: the server-connected mode the mockup shows. Windows and Linux clients refuse a brain that is not on the same machine (verbatim rule run here); the Mac app takes a wss URL (not run here). '
      'AURORA Device Bridge must carry both to the server with TLS and sign-in: the brain asked for none. Skyfall approvals are clicks on the Mac, so Decide cannot approve its steps. The Skyfall and Mac parts are not run here because they need macOS.')
def wall(c):
    c[1]='partial'; c[2]='NOCA VM dashboard + AURORA Workforce service'
    c[4]+='; NOCA/internal/vmdashboard/types.go:25; ev/desk.txt'
    c[5]='Lists target VMs only: VMView has six VM fields, none for worker, agent, task, or held state, which the mockup wall shows and counts. Missing: AURORA joins VM, sandbox, and task records. Not run here: needs running target VMs (KVM).'
def workers(c):
    c[4]+='; NOCA/internal/vmdashboard/server.go:57'
    c[5]+='. Watch is the noVNC proxy /ws/vm to the target VM (not run here); the screen is in that VM, not inside the OpenShell sandbox, which holds the agent (NOCA/README.md:32).'
def personal(c):
    c[3]=c[3].split(' Checked:')[0]
    c[4]=c[4].replace('; buzz/crates/buzz-relay/src/router.rs:535','')
for i,f in (('deskagent',desk),('wall',wall),('workers',workers),('personal',personal)): edit(i,f)
s=[l.replace('# MASTER: AURORA G1 INVENTORY (round 3, merged)','# MASTER: AURORA G1 INVENTORY (round 4)') for l in s]
for n,l in enumerate(s):
    if l.startswith('Result: 13 covered'):
        s[n]=l.replace('13 covered, 27 partial, 15 missing','11 covered, 29 partial, 15 missing').replace('Downgraded by the proof run: none.','Round 4 moved wall and deskagent to partial (section at the end, which overrides older text).')
s+=['','## Round 4 changes','',
 'Law (Device Bridge): neither desktop agent can be reached by the server as shipped. Freefall Windows and Linux clients accept only a brain on the same machine, and Skyfall serves MCP only over stdio. One AURORA service on the person\'s device, built from outside, serves both.','',
 'Rows changed: deskagent (covered to partial), wall (covered to partial, agrees with E0013 and E0014), workers (Watch citation added), personal (unsupported "one user" citation removed). Run: ev/desk.txt. Eight-row re-check: r4/sample.py, ev/sample.txt.']
s=[l for l in s if not re.match(r'\| (9 \| wall|11 \| deskagent) \|',l)]
s=[l.replace('ROWS PROVEN 13/13. SELFTEST','ROWS PROVEN 13/13, of which 11 back covered rows (the wall and deskagent chains prove less than those features claim). SELFTEST') for l in s]
open('master/MASTER.md','w').write('\n'.join(s))
