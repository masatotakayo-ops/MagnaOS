"""Every toast( call's title and body, variables filled with a sample word: does a closed list hold it?"""
import json,re
js=open('tree/aurora_slice/arabic_windows.js').read()
a=js.index('window.AURORA_AR_MORE={d:')+len('window.AURORA_AR_MORE={d:'); b=js.index(',\np:',a); c=js.index('};\nwindow.AURORA_AR_KEEP')
D=json.loads(js[a:b]); P=[re.compile(x[0]) for x in json.loads(js[b+4:c])]
base=open('tree/aurora_slice/arabic.js').read()
D.update(dict.fromkeys(re.findall(r"'((?:[^'\\\n]|\\.)*)':",base),1))
LIT=r"'((?:[^'\\]|\\.)*)'|`((?:[^`\\]|\\.)*)`"
def cases(expr):
    """the sentences an argument can draw: each branch of a top-level ?: is one; a variable becomes 7"""
    expr=expr.strip()
    out=[]; i=0; d=0; q=None; parts=[]; cur=''
    for ch in expr:
        if q:
            cur+=ch
            if ch==q and not cur.endswith('\\'+q): q=None
            continue
        if ch in '\'"`': q=ch
        elif ch in '([{': d+=1
        elif ch in ')]}': d-=1
        if d==0 and ch in '?:': parts.append((cur,ch)); cur=''; continue
        cur+=ch
    parts.append((cur,''))
    branches=[t for t,s in parts if s!='?'] if len(parts)>1 else [expr]
    for br in branches:
        br=br.strip()
        if not re.search(LIT,br): continue
        s=''; pos=0
        for m in re.finditer(LIT,br):
            gap=br[pos:m.start()]
            if re.search(r'\+\s*$',gap) and gap.strip()!='+' : s+='7'
            v=m.group(1) if m.group(1) is not None else re.sub(r'\$\{(?:[^{}]|\{[^{}]*\})*\}','7',m.group(2))
            s+=v.replace("\\'","'").replace('\\u201c','“').replace('\\u201d','”'); pos=m.end()
        if br[pos:].strip().startswith('+'): s+='7'
        if br.startswith(('a.','s.','t.','x.','n.','p.')) and not br.startswith("'") and re.match(r'[\w.\[\]()]+\s*\+',br) and not s.startswith('7'): s='7'+s
        if re.match(r'[^\'`]+\+',br) and not s.startswith('7'): s='7'+s
        out.append(s)
    return out
seen=set(); miss=[]; n=0
for f,a in json.load(open('toasts.json')):
    for arg in a:
        for s in cases(arg):
            s=s.strip()
            if s in seen or not re.search('[A-Za-z]{2}',s): continue
            seen.add(s); n+=1
            if not (s in D or any(p.search(s) for p in P)): miss.append(s)
print('toast sentences %d, translated %d, not %d'%(n,n-len(miss),len(miss)))
for m in miss: print('  MISS',m[:170])
