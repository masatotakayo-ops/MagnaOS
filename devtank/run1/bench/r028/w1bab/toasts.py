import re,json,glob
def args(s,i):
    d=0;q=None;a=[];cur='';stack=[]
    j=i
    while j<len(s):
        c=s[j]
        if q:
            cur+=c
            if c=='\\': cur+=s[j+1]; j+=2; continue
            if q=='`' and s[j:j+2]=='${': stack.append((q,d)); q=None; cur+='{'; d+=1; j+=2; continue
            if c==q: q=None
        else:
            if c in '\'"`': q=c; cur+=c
            elif c in '([{': d+=1; cur+=c
            elif c in ')]}':
                if d==0: break
                d-=1; cur+=c
                if stack and stack[-1][1]==d and c=='}': q=stack.pop()[0]
            elif c==',' and d==0: a.append(cur); cur=''
            else: cur+=c
        j+=1
    a.append(cur); return a
out=[]
for f in ['tree/aurora_slice/mockup.html','tree/aurora_slice/bridge.js','tree/aurora_slice/team.js','tree/aurora_slice/places_screen.js','tree/aurora_slice/admin_screen.js','tree/aurora_slice/settings_screen.js']:
    s=open(f).read()
    for m in re.finditer(r'(?<![\w.])toast\(',s):
        if s[m.start()-9:m.start()]=='function ': continue
        a=args(s,m.end())[:2]
        out.append((f.split('/')[-1],[x.strip() for x in a]))
json.dump(out,open('toasts.json','w'))
u=[]
for f,a in out:
    k=' ¦ '.join(a)
    if k not in u: u.append(k)
for i,k in enumerate(u): print(i,k[:330])
