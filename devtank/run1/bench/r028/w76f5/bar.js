// the top bar at 320x640, both languages: no control cut, nothing past the screen edge. local.py <tree> bar.js
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch(); let bad=0; for(const lang of ['en','ar']){
 const c=await b.newContext({viewport:{width:320,height:640},extraHTTPHeaders:{Authorization:'Bearer '+JSON.parse(process.env.TOKS).lena}}); const p=await c.newPage();
 await p.addInitScript(l=>localStorage.setItem('aurora.lang',l),lang); await p.goto(process.env.BASE+'/'); await p.waitForTimeout(2000);
 if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); }
 const r=await p.evaluate(()=>{ const bar=document.querySelector('[data-langswitch]').closest('#bar')||document.querySelector('#bar'); return [...bar.querySelectorAll('button')].filter(e=>e.checkVisibility()).map(e=>{ const b=e.getBoundingClientRect(); return [e.id||e.textContent.trim().slice(0,8),e.scrollWidth-e.clientWidth,Math.round(b.left),Math.round(b.right)]; }); });
 const cut=r.filter(x=>x[1]>0||x[2]<0||x[3]>320); bad+=cut.length; console.log(lang,cut.length?'FAIL':'PASS',JSON.stringify(cut.length?r:cut)); await c.close(); }
 await b.close(); process.exit(bad?1:0); })();
