import shutil,subprocess,json,os,tempfile
H=os.path.dirname(os.path.abspath(__file__))
import re
def cut(a,b): return lambda s: s[:s.index(a)]+s[s.index(b,s.index(a)):]
P={'behind':(lambda s:s.replace('.win{max-height:calc(100vh - 223px)!important;','.win{',1),'airgap,updates'),
   'controls':(cut('#bar .l,#bar .r{gap:0','.win div:has(>.en-tile)'),'_desk'),
   'outside':(cut('.win .ag-tr,.win .ag-tr.ag-b{','.win .sy-grid{'),'airgap'),
   'overlap':(lambda s:s.replace('.win div:has(>.en-tile){grid-template-columns:minmax(0,1fr)!important}','',1),'orgchart')}
for name,(change,ids) in P.items():
    d=tempfile.mkdtemp(); shutil.copytree(H+'/tree',d+'/t')
    f=d+'/t/aurora_slice/brand.py'; s=open(f).read(); t=change(s); assert t!=s,name; open(f,'w').write(t)
    lang='ar' if name=='overlap' else 'en'
    subprocess.run(['python3','-B',H+'/local.py',d+'/t',H+'/walk.js',d+'/o.json',ids,'tiny',lang],capture_output=True,env=dict(os.environ,LT='120'),timeout=130)
    r=json.load(open(d+'/o.json'))['res']; n=sum(len(v['bad'].get(name,[])) for v in r.values())
    print(name,'RED' if n else 'green',n); shutil.rmtree(d)
