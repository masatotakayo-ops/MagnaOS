p='tree/aurora_slice/arabic.js'; s=open(p).read()
def sub(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
sub(""" const KEY='aurora.lang',""",""" /* the other windows' words (arabic_windows.js): a word already above wins */
 const MORE=window.AURORA_AR_MORE||{d:{},p:[]}, KEEP=window.AURORA_AR_KEEP||(()=>{});
 for(const k in MORE.d) if(!Object.prototype.hasOwnProperty.call(D,k)) D[k]=MORE.d[k];
 /* a captured part that is itself one of AURORA's words is translated too */
 for(const [rx,ar] of MORE.p) P.push([new RegExp(rx),m=>ar.replace(/\\$([1-9])/g,(_,i)=>{ const v=m[+i]||''; return Object.prototype.hasOwnProperty.call(D,v)?D[v]:v; })]);
 const KEY='aurora.lang',""")
sub("""[data-langswitch]';""","""[data-langswitch],[translate="no"]';""")
sub("""m.addedNodes.forEach(walk)""","""m.addedNodes.forEach(n=>{ if(n.nodeType===1) KEEP(n); walk(n); })""")
sub("""watch.disconnect(); walk(h);""","""watch.disconnect(); KEEP(h); walk(h);""")
sub(""" const look=s=>{ const t=s.replace(/\\s+/g,' ').trim(); if(!t) return null;""",""" /* the mockup writes the company's own name where its sample says Fabline: look the sentence up as Fabline, then put the name back */
 const look=s=>{ const co=window.COMPANY&&window.COMPANY.n; if(!co||co==='Fabline'||s.indexOf(co)<0) return find(s);
  const r=find(s.split(co).join('Fabline')); return r==null?null:r.split('Fabline').join(co); };
 const find=s=>{ const t=s.replace(/\\s+/g,' ').trim(); if(!t) return null;""")
open(p,'w').write(s)
p='tree/aurora_slice/brand.py'; s=open(p).read()
sub('b"<script>" + _script("arabic.js")','b"<script>" + _script("arabic_windows.js") + b"</script><script>" + _script("arabic.js")') if False else sub('_script("arabic.js") + b"</script>"','_script("arabic_windows.js") + b"</script><script>" + _script("arabic.js") + b"</script>"')
open(p,'w').write(s)
