#!/usr/bin/env python3
"""python3 sample.py [MASTER.md] [--plant]  Slot 4: eight rows drawn with random.Random(4) (the round number).
Every path:line the row cites must hold the token judged to show the row's claim; two claims that need a
citation at all (Watch, one user) are checked as claims. --plant shifts each cited line by 40. Exit 1 on any FAIL.
Limit: a token on a line shows the line is the named thing, not that the code runs."""
import json,os,random,re,sys
H=os.path.dirname(os.path.abspath(__file__)); B='/tmp/claude-0/s/810509977660/bench'
args=[a for a in sys.argv[1:] if a!='--plant']; shift=40 if '--plant' in sys.argv else 0
M=args[0] if args else os.path.join(H,'..','MASTER.md')
ids=[x['id'] for x in json.load(open(os.path.join(H,'../../../../spec/features.json')))]
pick=random.Random(4).sample(ids,8)
TOK={'mcp':'/mcp|skills|Workspace MCP|project_mcp_set|mcp_set|fn save|fn create',
 'workers':'approval|approv|ApprovalRequired|sandbox|Sandbox|RespondDecision|Codex|/ws/vm',
 'groups':'PUT_USER|CREATE_GROUP|REMOVE_USER|validate_put_user|persist_remove_user|join_channel_as_self|decide_member_put|GROUP_PEOPLE_ONLY|never agents|handle_create_group|persist_put_user|MemberRole|insert_event_with_thread|KIND_CANVAS|KIND_FORUM_VOTE|create_channel_type',
 'personal':'edge_(cloudd|agents)_upstream|one person|operator/communities',
 'budgets':'budgets|usage/record|scope',
 'settings':'settings','activity':'/events|/runs|/api/events',
 'agents':'AGENT_PROFILE|/agents/api/agents|Keys::generate|set_agent_owner|MemberRole|Bot|build_add_member|verify_auth_tag|member_role|add_policy|agent_presence|channel_add_policy|DROP CONSTRAINT'}
rows={}
for l in open(M):
    c=[x.strip() for x in l.split('|')]
    if len(c)>6 and c[1] in ids and c[2] in('covered','partial','missing'): rows.setdefault(c[1],c)
print('sample',' '.join(pick)); bad=n=0
for i in pick:
    c=rows[i]; fails=[]
    for p,k in dict.fromkeys(re.findall(r'([A-Za-z0-9_./-]+\.[A-Za-z]+):(\d+)',c[4]+' '+c[5])):
        f=os.path.join(B,p); L=open(f,errors='replace').read().split('\n') if os.path.exists(f) else []
        j=int(k)+shift; t=L[j-1].strip() if 0<j<=len(L) else ''; n+=1
        if not re.search(TOK[i],t): fails.append(f'{p}:{k} holds: {t[:90]!r}')
    if i=='workers' and '/ws/vm' not in c[4] and 'internal/vmdashboard/server.go:57' not in c[5]:
        fails.append('row claims Screen workers with Watch and cites no live-view line')
    if i=='personal' and '(one user)' in c[4]:
        fails.append('claim "(one user)": router.rs:535 is the operator API that lists and provisions communities; no user count there')
    bad+=bool(fails); print(('FAIL' if fails else 'OK  '),i,c[2]); [print('      ',x) for x in fails[:4]]
    if len(fails)>4: print('       ... and',len(fails)-4,'more')
print(f'rows failed {bad}/8, line references read {n}'); sys.exit(bool(bad))
