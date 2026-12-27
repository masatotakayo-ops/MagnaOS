import json,re,sys
h=json.load(open('harvest.json')); js=open('tree/aurora_slice/arabic.js').read()
have=set(re.findall(r"'((?:[^'\\\n]|\\.)*)':",js))
names=set()
for x in h['store']:
    if x.startswith('Get '): names.add(x[4:])
order=['gate','home','store','engines','mcp','terminal','vscode','devices','sovconn','airgap','updates','backups','channels','compliance','orgchart','integrations','passwords','widgets','wall','stage','setup']
seen=set(); out=[]
for k in order:
    for x in h.get(k,[]):
        if x in seen or x in have or x in names: continue
        seen.add(x)
        if re.fullmatch(r'Get .+',x) or re.fullmatch(r'.+, [^,]+, from (Runtipi|Coolify|Umbrel|Hand-written|AURORA)',x): continue
        if not re.search('[A-Za-z]{2}',x): continue
        if re.fullmatch(r'[\w.\-]*[/_@][\w.\-/@:]*',x) or re.fullmatch(r'v?[\d.]+( to [\d.]+)?',x) or re.fullmatch(r'[A-Z][a-z]?[A-Za-z]?',x) and len(x)<=2: continue
        out.append((k,x))
json.dump(out,open('todo.json','w'))
import collections; print(len(out), collections.Counter(k for k,_ in out), sum(len(x) for _,x in out))
