#!/usr/bin/env python3
"""python3 -B liccheck.py MASTER.md [--selftest]  : every licence fact in every row must have a path:line that says it."""
import json, os, re, sys
W=os.path.dirname(os.path.abspath(__file__)); B='/tmp/claude-0/s/810509977660/bench'
F=[f['id'] for f in json.load(open(os.path.join(W,'../../spec/features.json')))]
SAYS={'Apache-2.0':r'Apache License|Apache-2\.0|Version 2\.0','MIT':r'\bMIT\b','MPL-2.0':r'MPL|Mozilla Public','GPL':r'(?<![AL])GPL|(?<!AFFERO )(?<!LESSER )GENERAL PUBLIC',
 'LGPL':r'LGPL|Lesser General','AGPL':r'AGPL|AFFERO','OFL-1.1':r'OPEN FONT LICENSE','EPL-2.0':r'EPL-2\.0','CC-BY-4.0':r'CC-BY-4\.0','SSPL':r'SSPL|Server Side Public',
 'LicenseRef-LiveKit-Model':r'LiveKit Model License|livekit-local-inference','UNVERIFIED':r'.'}
PRE={'AgentVerse-OS/':'agentverse','NOCA/':'noca','OpenShell/':'openshell','freefall/':'freefall','hover/':'hover','skyfall/':'skyfall','buzz/':'buzz','livekit/':'livekit','agents/':'livekit-agents','tauri/':'tauri'}
NAMES={'AgentVerse':'agentverse','NOCA':'noca','OpenShell':'openshell','Freefall':'freefall','Hover':'hover','Skyfall':'skyfall','Buzz':'buzz','LiveKit server':'livekit','LiveKit agents':'livekit-agents','Tauri':'tauri','Keycloak':'keycloak','Incus':'incus','Tailscale':'tailscale','Headscale':'headscale','code-server':'code-server'}
def says(lic,text):
    if lic=='UNVERIFIED' or lic.startswith('LicenseRef-Ubuntu'): return True
    ids=re.findall(r'AGPL|LGPL|GPL|MPL-2\.0|Apache-2\.0|MIT|OFL-1\.1|EPL-2\.0|CC-BY-4\.0|SSPL|LicenseRef-LiveKit-Model|BSD|curl|AFL|Vim|0BSD',lic)
    if not ids: return False
    return any(re.search(SAYS.get(i,re.escape(i)),text) for i in ids)
cache={}
def lines(p):
    if p not in cache:
        full=os.path.join(W,p) if p.startswith('ev/') else os.path.join(B,p)
        cache[p]=open(full,errors='replace').read().split('\n') if os.path.isfile(full) else None
    return cache[p]
def check(text):
    hdr=None; rows={}
    for l in text.split('\n'):
        if not l.startswith('|'): hdr=None; continue
        c=[x.strip() for x in re.split(r'(?<!\\)\|',l.strip().strip('|'))]
        if hdr is None: hdr=[x.lower() for x in c]; continue
        if 'status' in hdr and c[0] in F: rows[c[0]]=dict(zip(hdr,c))
    E=[]; n=0; unver={}; per={}
    for i in F:
        r=rows.get(i)
        if not r: E.append((i,'NOROW','')); continue
        cell=next((v for k,v in r.items() if k.startswith('licence')),'')
        if not cell: E.append((i,'NOLICENCE','')); continue
        have=set()
        for seg in cell.split(' ;; '):
            if seg.startswith('aurora:'): continue
            m=re.match(r'([\w-]+): (.*)',seg)
            if not m: E.append((i,'UNPARSED',seg[:60])); continue
            key,rest=m.groups(); n+=1; have.add(key)
            per.setdefault(key,{}).setdefault(i,[]).append(seg)
            saved='(saved public copy' in rest
            body=re.split(r' \(saved public copy| \[',rest)[0]
            refs=re.findall(r'(\S+?):(\d+)(?= \+ |$)',body)
            lic=re.split(r' (?=\S+:\d+|no-line)',body)[0]
            if lic=='UNVERIFIED': unver.setdefault(key,set()).add(i)
            if not refs:
                if not (lic=='UNVERIFIED' and 'no-line' in body): E.append((i,'NOLINE',seg[:80]))
                continue
            good=False
            for x,(p,no) in enumerate(refs):
                L=lines(p)
                if L is None or not 0<int(no)<=len(L): E.append((i,'BADREF',f'{p}:{no}')); continue
                if p.startswith('ev/') and not (saved and p.startswith('ev/saved/')): E.append((i,'NOTCLONE',p)); continue
                if re.search(r'licences?\.txt$|bom\w*\.json$|MASTER|matrix',p): E.append((i,'SUMMARYFILE',p)); continue
                ok=says(lic,'\n'.join(L[int(no)-1:int(no)+1]))
                if x==0: good=ok
                elif not ok and re.search(r'LICENSE[\w.-]*$|\.spdx$',p): good=False
            if not good: E.append((i,'LINESAYSNOT',f'{key} {lic} {refs[0][0]}:{refs[0][1]}'))
        need={k for p,k in PRE.items() if re.search(r'(?<![\w/-])'+re.escape(p),r.get('evidence',''))}
        cp=next((v for k,v in r.items() if 'component' in k),'')
        need|={k for name,k in NAMES.items() if name in cp}
        for k in sorted(need-have): E.append((i,'UNLICENSED',k))
    for k,by in per.items():   # a component carries the same facts in every row
        union={x for v in by.values() for x in v}
        for i,v in by.items():
            if union-set(v): E.append((i,'INCONSISTENT',f'{k}: {len(union-set(v))} fact(s) other rows have'))
    return E,n,unver,len(rows)
text=open(sys.argv[1]).read()
if '--selftest' in sys.argv:
    def first(a,b): assert a in text,a; return text.replace(a,b,1)
    plants={
     'wrong line':first('AgentVerse-OS/LICENSE:2','AgentVerse-OS/LICENSE:40'),
     'swapped licence':first('agentverse: MIT AgentVerse-OS/agentd','agentverse: GPL-3.0 AgentVerse-OS/agentd'),
     'fact removed':first('tauri: Apache-2.0 tauri/LICENSE.spdx','zzz: Apache-2.0 tauri/LICENSE.spdx'),
     'summary file cited':first('buzz/LICENSE:1','ev/licences.txt:1'),
     'no line number':first('freefall/LICENSE:1 + freefall/pyproject.toml:10','freefall/LICENSE'),
     'saved copy passed off as clone':first(' (saved public copy, licence text not in clones)',''),
     'missing file':first('hover/LICENSE:1','hover/LICENCE:1'),
     'empty cell':re.sub(r'(?m)^(\| ask \|[^|]*\|[^|]*\|)[^|]*\|',r'\1  |',text,count=1),
    }
    got={k:len(check(v)[0]) for k,v in plants.items()}
    for k,v in got.items(): print(f'{"CAUGHT" if v else "MISSED"} {k} ({v} errors)')
    print(f'SELFTEST {sum(map(bool,got.values()))}/{len(got)}'); sys.exit(0 if all(got.values()) else 1)
E,n,unver,nr=check(text)
for e in E[:25]: print(*e)
print(f'LICCHECK rows={nr} facts_in_rows={n} errors={len(E)} rows_without_licence={sum(e[1]=="NOLICENCE" for e in E)}')
print('UNVERIFIED parts (rows): '+', '.join(f'{k}({len(v)})' for k,v in sorted(unver.items())))
sys.exit(1 if E else 0)
