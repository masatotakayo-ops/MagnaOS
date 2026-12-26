#!/usr/bin/env python3
"""ifcheck: every non-covered row of a gap matrix must name an exact outside interface.
  ifcheck.py gen                      resolve spec.py to interfaces.tsv (path, line, proxy flag)
  ifcheck.py check MATRIX [TSV]       verify TSV against the clones and MATRIX
  ifcheck.py master MATRIX            count non-covered rows whose own cited lines declare an interface
"""
import os, re, sys, subprocess
B='/tmp/claude-0/s/810509977660/bench'
HERE=os.path.dirname(os.path.abspath(__file__))
NONE_SCOPE=['AgentVerse-OS/cloudd/src','AgentVerse-OS/agents/src','AgentVerse-OS/agentd/src','AgentVerse-OS/desktop/src','buzz/crates']
DECL=re.compile(r'\.route\(|^\s*rpc \w+\(|^pub const KIND_\w+: u32|CLOUDD_[A-Z_]+|func \(s \*\w+Service\) [A-Z]')
def lines(p): return open(os.path.join(B,p),errors='replace').read().split('\n')
def rows(m):
    out={}
    for l in open(m):
        c=[x.strip() for x in l.strip().strip('|').split('|')]
        if len(c)>=5 and c[1] in('covered','partial','missing'): out[c[0]]=c
    return out
def absent(rx):
    scope=[s for s in NONE_SCOPE] if not rx.startswith('new Audio') else ['AgentVerse-OS/desktop/src']
    r=subprocess.run(['grep','-rIlE',rx]+scope,cwd=B,capture_output=True,text=True)
    return r.returncode==1, r.stdout.split()
def via(p):
    if p.startswith('AgentVerse-OS/cloudd/src/api.rs') or p=='AgentVerse-OS/agents/src/main.rs': return 'aurora-proxy(E0005)'
    return '-'
def gen():
    ns={}; exec(open(os.path.join(HERE,'spec.py')).read(),ns)
    out=['feature\tclass\tinterface\tpath\tline\tmust_match\tvia']; bad=0
    for f,c,n,p,rx in ns['S']:
        if p=='-': out.append(f'{f}\t{c}\t{n}\t-\t0\t{rx}\t-'); continue
        hit=[i for i,l in enumerate(lines(p),1) if re.search(rx,l)]
        if not hit: print('NO LINE',f,p,rx); bad+=1; continue
        v=via(p) if '.route(' in lines(p)[hit[0]-1] and '/api/internal/' not in rx else '-'
        out.append(f'{f}\t{c}\t{n}\t{p}\t{hit[0]}\t{rx}\t{v}')
    open(os.path.join(HERE,'interfaces.tsv'),'w').write('\n'.join(out)+'\n')
    print('wrote',len(out)-1,'rows, unresolved',bad); return bad
def check(m,t):
    M=rows(m); need={f for f,c in M.items() if c[1]!='covered'}
    E=[l.split('\t') for l in open(t).read().split('\n')[1:] if l]
    errs=[]; best={}
    rank={'public':4,'app':3,'doc':2,'internal':1,'none':0}
    for f,c,n,p,ln,rx,v in E:
        if f not in M: errs.append(f'{f}: not a matrix feature')
        if c=='none':
            ok,h=absent(rx)
            if not ok: errs.append(f'{f}: "none" claim false, matches in {h[:3]}')
        else:
            try: line=lines(p)[int(ln)-1]
            except Exception: errs.append(f'{f}: cannot open {p}:{ln}'); continue
            if not re.search(rx,line): errs.append(f'{f}: {p}:{ln} does not match {rx}')
            if '.route(' in line and re.match(r'AgentVerse-OS/(cloudd|agents)/',p) and '/api/internal/' not in line and 'aurora-proxy' not in v:
                errs.append(f'{f}: unauthenticated AgentVerse route without proxy')
        if rank[c]>rank.get(best.get(f),-1): best[f]=c
    for f in sorted(need-set(best)): errs.append(f'{f}: non-covered row with no interface entry')
    cnt={k:sorted(f for f in need if best.get(f)==k) for k in rank}
    print(f'non-covered rows: {len(need)}; entries: {len(E)}; errors: {len(errs)}')
    for k,v in cnt.items(): print(f'best interface = {k}: {len(v)} {" ".join(v)}')
    print('AgentVerse route entries behind proxy:',sum('aurora-proxy' in e[6] for e in E))
    for e in errs: print('ERR',e)
    return 1 if errs else 0
def master(m):
    M=rows(m); need={f:c for f,c in M.items() if c[1]!='covered'}; yes=[]; no=[]
    for f,c in need.items():
        ok=False
        for p,n in re.findall(r'([\w./-]+\.\w+):(\d+)',' '.join(c[3:5])):
            try:
                if DECL.search(lines(p)[int(n)-1]): ok=True
            except Exception: pass
        (yes if ok else no).append(f)
    print(f'non-covered rows: {len(need)}; cite a route, rpc, kind, service method or env line: {len(yes)}; do not: {len(no)}')
    print('with:',' '.join(yes)); print('without:',' '.join(no))
if __name__=='__main__':
    a=sys.argv
    if a[1]=='gen': sys.exit(gen())
    if a[1]=='master': master(a[2])
    else: sys.exit(check(a[2], a[3] if len(a)>3 else os.path.join(HERE,'interfaces.tsv')))
