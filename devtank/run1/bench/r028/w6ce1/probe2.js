const {chromium}=require('playwright'); const B=process.env.BASE,T=JSON.parse(process.env.TOKS);
const Q={orgchart:'.sy-nm>.lbl'};
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}); const c=await b.newContext({viewport:{width:360,height:740},reducedMotion:'reduce',extraHTTPHeaders:{Authorization:'Bearer '+T.lena}}); const p=await c.newPage(); await p.goto(B+'/'); await p.waitForTimeout(1500);
 if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); }
 for(const [id,q] of Object.entries(Q)){ await p.evaluate(()=>document.querySelectorAll('.win [aria-label="Close"]').forEach(x=>x.click())); await p.waitForTimeout(200); await p.evaluate(i=>AURORA_OPEN(i),id); await p.waitForTimeout(700);
  console.log('##',id, await p.evaluate(q=>{ const e=[...document.querySelectorAll('.win '+q)].find(e=>e.getBoundingClientRect().width); if(!e) return 'none'; const par=e.parentElement; return par.parentElement.className+' / '+par.parentElement.parentElement.className+' | '+par.parentElement.outerHTML.replace(/<svg.*?<\/svg>/g,'').slice(0,900)+' | parent '+Math.round(par.getBoundingClientRect().left)+'..'+Math.round(par.getBoundingClientRect().right)+' el '+Math.round(e.getBoundingClientRect().left)+'..'+Math.round(e.getBoundingClientRect().right); },q)); }
 await b.close(); })();
