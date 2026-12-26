#!/usr/bin/env python3
"""Plant 6 defects in interfaces.tsv; ifcheck must report each one."""
import os, subprocess, sys, tempfile
H=os.path.dirname(os.path.abspath(__file__)); M=os.path.join(H,'../../r001/w961d/matrix.md')
base=open(os.path.join(H,'interfaces.tsv')).read().rstrip('\n').split('\n')
def edit(feature, col, val):
    out=[]; done=False
    for l in base:
        c=l.split('\t')
        if c[0]==feature and not done: c[col]=val; done=True
        out.append('\t'.join(c))
    return out
cases={'wrong line':edit('ask',4,'1'),'missing file':edit('decide',3,'AgentVerse-OS/nope.rs'),
 'proxy dropped':edit('ask',6,'-'),'row removed':[l for l in base if not l.startswith('orgchart\t')],
 'false none':edit('events',5,'wallpaper'),'unknown feature':base+['nosuch\tpublic\tx\tAgentVerse-OS/LICENSE\t1\t.\t-']}
caught=0
for n,rows in cases.items():
    with tempfile.NamedTemporaryFile('w',suffix='.tsv',delete=False) as f: f.write('\n'.join(rows)+'\n')
    r=subprocess.run([sys.executable,'-I',os.path.join(H,'ifcheck.py'),'check',M,f.name],capture_output=True,text=True); os.unlink(f.name)
    e=[x for x in r.stdout.split('\n') if x.startswith('ERR')]; caught+=r.returncode==1
    print(f'{n}: exit {r.returncode}; {e[0] if e else "NOT CAUGHT"}')
print(f'caught {caught} of {len(cases)}'); sys.exit(caught!=len(cases))
