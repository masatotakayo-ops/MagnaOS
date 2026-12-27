import json,sys,re,collections
r=json.load(open(sys.argv[1]))['res']
miss=[k for k,v in r.items() if v.get('missing')]; print('missing',miss)
g=collections.defaultdict(list)
for k,v in r.items():
    vw,l,i=k.split(' ')
    for kind,a in (v['bad'] or {}).items():
        for t in a:
            path=t.split(' in ',1)[1] if ' in ' in t else t
            g[(vw,i,kind,path)].append(l+': '+t.split(' in ')[0])
for key,v in sorted(g.items()): print(*key,len(v),v[0])
