import re
def read(p): return open(p,encoding='utf-8').read().split('\n')
def blocks(lines):
    """split a conflicted file into plain lines and conflict groups (nested markers kept flat)"""
    out=[];i=0;depth=0;cur=None
    for l in lines:
        if l.startswith('<<<<<<<'):
            if depth==0: cur=[]
            depth+=1; cur.append(l); continue
        if depth:
            cur.append(l)
            if l.startswith('>>>>>>>'):
                depth-=1
                if depth==0: out.append(cur); cur=None
            continue
        out.append(l)
    return out
# brand.py
p='aurora_slice/brand.py'; L=read(p); out=[]
for b in blocks(L):
    if isinstance(b,str): out.append(b); continue
    one=next(l for l in b if '.win .st-ov{display:block}' in l).replace('}</style>"','}"')
    tiny=next(l for l in b if l.lstrip().startswith('"@media (max-width:340px){#bar #clock'))
    phone=next(l for l in b if '@media (max-width:340px){#bar .l>img' in l).replace('</style>"','"')
    if one.rstrip().endswith('anywhere}}') : one=one.rstrip()+'"'
    s=next(i for i,l in enumerate(b) if 'Arabic in the Workflows window' in l); e=next(i for i,l in enumerate(b) if '"<link rel=' in l and 'arabic_work.js' in l)
    scripts=next(l for l in b if 'arabic_work.js' in l)
    scripts=scripts.replace('_script("arabic_work.js") + _script("arabic.js")','_script("arabic_windows.js") + b"</script><script>" + _script("arabic_admin.js") + b"</script><script>" + _script("arabic_work.js") + b"</script><script>" + _script("arabic.js")')
    out+= [one,tiny,phone]+b[s:e]+[scripts]
# the two FIXES headers: take wb2a3's (the last block above ends before them), add its schedule fix
open(p,'w',encoding='utf-8').write('\n'.join(out))
