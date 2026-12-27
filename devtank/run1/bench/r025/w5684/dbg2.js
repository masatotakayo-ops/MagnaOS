const {chromium}=require('playwright'); const T=JSON.parse(process.env.TOKS), B=process.env.BASE;
(async()=>{ const b=await chromium.launch(); const c=await b.newContext({viewport:{width:390,height:844},extraHTTPHeaders:{Authorization:'Bearer '+T.lena}}); const p=await c.newPage();
 await p.goto(B+'/'); await p.waitForTimeout(1200); await p.click('#gate .btn'); await p.waitForTimeout(2500);
 for(const l of ['en','ar']){ await p.evaluate(l=>AURORA_LANG.set(l),l); await p.evaluate(()=>AURORA_OPEN('work')); await p.waitForTimeout(900);
  console.log(l, await p.evaluate(()=>{ const e=document.querySelector('.win[data-id="work"] .wb .tt'), k=document.querySelector('#clock'); return [e.clientWidth,e.scrollWidth,e.outerHTML.slice(0,700),getComputedStyle(e).whiteSpace,getComputedStyle(e).overflow,k.clientWidth,k.scrollWidth,getComputedStyle(k).display]; }));
 } await b.close(); })();
