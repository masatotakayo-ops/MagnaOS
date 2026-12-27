#!/usr/bin/env python3
"""python3 check.py [--rows rows.json] [--breaks] measured*.json
Fails unless the inventory matches what the live stack served. No Docker needed for this step."""
import json,os,re,sys,copy
H=os.path.dirname(os.path.abspath(__file__))
def load(p): return json.load(open(p))
def lines(t): return {x.strip() for x in (t or '').split('\n') if x.strip()}
def server_data(m):
    """screen -> passes in which it shows a line that neither control has and that carries server state"""
    toks=set()
    for s in m['state'].values():
        toks|=set(s['jobs'])|{d['title'] for d in s['decide'].values()}
        toks|={s['text']} if s['text'] else set()
    hit={}
    for name,p in m['pass'].items():
        for sc in m['screens']:
            new=lines(p[sc])-lines(m['control'][0][sc])-lines(m['control'][1][sc])
            if any(t in x for x in new for t in toks if not x.startswith('Ask your team:')):   # the typed echo is not server data
                hit.setdefault(sc,set()).add(name)
    return hit
# one job card: the mockup's own timers move it between these four views, so one run may see it on only some
CARD={'au/now','au/done','app/widgets','panel/simple-mode'}
def check(inv,ms,tree):
    rows,bad=inv['rows'],[]
    screens=set().union(*[set(m['screens']) for m in ms])
    hit={}
    for m in ms:
        for k,v in server_data(m).items(): hit.setdefault(k,set()).update(v)
    calls={c for m in ms for c in m['calls'].get('ask',[])}
    svc=open(os.path.join(tree,'deploy/staging/slice_service.py')).read()
    feats=load(os.path.join(tree,'spec/features.json')); feats=feats if isinstance(feats,list) else feats['features']
    bad+=[f'screen without a row: {s}' for s in sorted(screens-set(rows))]
    bad+=[f'row for a screen that was not found: {s}' for s in sorted(set(rows)-screens)]
    seen={f for r in rows.values() for f in r['features']}; ids={f['id'] for f in feats}
    bad+=[f'feature on no screen and not excused: {f}' for f in sorted(ids-seen-set(inv['no_screen']))]
    bad+=[f'unknown feature id: {f}' for f in sorted(seen-ids)]
    for sc,r in rows.items():
        if r['backing']=='live' and sc not in hit and not (sc in CARD and CARD&set(hit)): bad.append(f'{sc}: claims live, no server data was seen on it')
        elif r['backing']=='stand-in' and sc in hit: bad.append(f'{sc}: marked stand-in but shows server data in {sorted(hit[sc])}')
        elif r['backing']=='live-input' and not set(r['routes'])<=calls: bad.append(f'{sc}: claims to send to {r["routes"]}, saw {sorted(calls)}')
        elif r['backing'] not in ('live','live-input','stand-in'): bad.append(f'{sc}: backing {r["backing"]}')
        if r['backing']!='stand-in' and not r['routes']: bad.append(f'{sc}: live without a route')
        if not r['reason'].strip(): bad.append(f'{sc}: no reason')
        for q in r['routes']:
            if f'"{q.split()[1]}"' not in svc: bad.append(f'{sc}: route {q} is not in slice_service.py')
        if r['adapter'] and not os.path.exists(os.path.join(tree,r['adapter'])): bad.append(f'{sc}: no file {r["adapter"]}')
    return bad,hit,ids
a=sys.argv[1:]; rp=os.path.join(H,'rows.json'); tree=os.path.join(H,'../../r022/we0c1/master'); breaks='--breaks' in a
if '--rows' in a: rp=a.pop(a.index('--rows')+1); a.remove('--rows')
if '--tree' in a: tree=a.pop(a.index('--tree')+1); a.remove('--tree')
ms=[load(p) for p in a if p!='--breaks']
inv=load(rp) if os.path.exists(rp) else {'rows':{},'no_screen':{}}
bad,hit,ids=check(inv,ms,tree)
for b in bad[:200]: print('FAIL',b)
R=inv['rows']; n=lambda b:sum(r['backing']==b for r in R.values())
live={f for r in R.values() if r['backing']!='stand-in' for f in r['features']}
print(f"screens found {len(set().union(*[set(m['screens']) for m in ms]))}, rows {len(R)}: live {n('live')}, live-input {n('live-input')}, stand-in {n('stand-in')} "
      f"(of them {sum(r['backing']=='stand-in' and bool(r['routes']) for r in R.values())} have a route the screen does not use)")
print(f"features {len(ids)}: on a screen with any live wiring {len(live)}: {', '.join(sorted(live))}")
for i,m in enumerate(ms):
    h=server_data(m); open_=[s for s,v in h.items() if 'reload_open' in v]; done=[s for s,v in h.items() if 'reload_done' in v]
    print(f"run file {i+1}: API calls on page load {m['calls']['on_load']}; screens with server data after reload: decision open {len(open_)}, job done {len(done)}; outside hosts asked {sorted(set(m['outside']))}; page errors {len(m['errors'])}")
print(f'problems: {len(bad)}')
if breaks:
    def f(name,fn):
        x=copy.deepcopy(inv); fn(x['rows']); n_=len(check(x,ms,tree)[0]); print(('CAUGHT ' if n_>len(bad) else 'MISSED ')+name); return n_>len(bad)
    res=[f('row dropped',lambda r:r.pop('au/inbox')), f('mockup screen claimed live',lambda r:r['au/people'].update(backing='live',routes=['GET /state'])),
         f('live screen marked stand-in',lambda r:r['au/decide'].update(backing='stand-in')), f('route that does not exist',lambda r:r['app/ledger'].update(routes=['GET /spend'])),
         f('adapter file that does not exist',lambda r:r['app/passwords'].update(adapter='aurora_contracts/adapters/vault.py')),
         f('feature left with no screen',lambda r:[v['features'].remove('passwords') for v in r.values() if 'passwords' in v['features']]),
         f('empty reason',lambda r:r['app/updates'].update(reason=' '))]
    print(f'planted breaks caught {sum(res)} of {len(res)}')
sys.exit(1 if bad else 0)
