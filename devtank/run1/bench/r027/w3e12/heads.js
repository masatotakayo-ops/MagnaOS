const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}); const c=await b.newContext({viewport:{width:1280,height:800},reducedMotion:'reduce',extraHTTPHeaders:{Authorization:'Bearer '+JSON.parse(process.env.TOKS).lena}}); const p=await c.newPage(); await p.goto(process.env.BASE+'/'); await p.waitForTimeout(1500);
 await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); const heads=new Set(), count={};
 for(const id of await p.evaluate(()=>AURORA_APPS())){ await p.evaluate(()=>document.querySelectorAll('.win [aria-label="Close"]').forEach(x=>x.click())); await p.waitForTimeout(200); await p.evaluate(id=>AURORA_OPEN(id),id); await p.waitForTimeout(500);
  const r=await p.evaluate(id=>{ const w=document.querySelector('.win[data-id="'+id+'"]'); if(!w) return null; const t=e=>[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.nodeValue.replace(/\s+/g,' ').trim()).filter(x=>/[A-Za-z]{2}/.test(x));
   return {h:[...w.querySelectorAll('.wb *, h1, h2, p.sub')].flatMap(t), all:[...new Set([...w.querySelectorAll('button,button *, .lbl, th, .pill, .au-it *')].flatMap(t))]}; },id);
  if(!r) continue; r.h.forEach(x=>heads.add(x)); r.all.forEach(x=>count[x]=(count[x]||0)+1); }
 for(const [k,v] of Object.entries(count)) if(v>=2) heads.add(k);
 require('fs').writeFileSync(process.argv[2],JSON.stringify([...heads])); await b.close(); })();
