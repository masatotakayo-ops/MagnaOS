const {chromium}=require('playwright'); const B=process.env.BASE, T=JSON.parse(process.env.TOKS);
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']});
 const c=await b.newContext({viewport:{width:360,height:740},extraHTTPHeaders:{Authorization:'Bearer '+T.lena}}), p=await c.newPage();
 await p.goto(B+'/'); await p.waitForTimeout(1200); await p.locator('[data-langswitch]').first().evaluate(e=>{ if(window.AURORA_LANG.get()!=='ar') e.click(); });
 await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); await p.evaluate(()=>AURORA_OPEN('ask')); await p.waitForTimeout(1000);
 await p.fill('#askIn','Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads'); await p.press('#askIn','Enter'); await p.waitForTimeout(3500); await p.evaluate(()=>AURORA_OPEN('ask')); await p.waitForTimeout(1000);
 console.log(await p.evaluate(()=>{ const t=document.querySelector('.win .wb .tt'); const d=e=>e.tagName+'.'+e.className+' '+Math.round(e.getBoundingClientRect().width)+' sw'+e.scrollWidth; const o=[d(t.parentElement),d(t),...[...t.querySelectorAll('*')].filter(e=>!e.closest('svg')||e.tagName==='svg').map(d), ...[...t.parentElement.querySelectorAll('.ct')].map(d)];
  const hit=[...document.querySelectorAll('.win .wc *')].reverse().find(e=>/اليوم/.test(e.textContent)&&e.textContent.length<30); if(hit){ let a=hit; for(let i=0;i<4;i++){ o.push('HIT '+d(a)+' '+a.outerHTML.slice(0,200)); a=a.parentElement; } } return o.join('\n'); }));
 await b.close(); })();
